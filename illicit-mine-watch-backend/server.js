const express = require('express');
const cors = require('cors');
const bcrypt = require('bcryptjs'); 
const jwt = require('jsonwebtoken'); 
const pool = require('./db'); 
const multer = require('multer'); 
const fs = require('fs');         
const path = require('path');     
const PDFDocument = require('pdfkit'); 
const nodemailer = require('nodemailer'); // <-- Added for email dispatch
require('dotenv').config();

const app = express();

// Middleware
app.use(cors());
app.use(express.json());

// ==========================================
// 0. AUTO-UPDATE DATABASE & CONFIGURE STORAGE
// ==========================================
const REPORTS_STORAGE_DIR = path.join(__dirname, 'data', 'reports');

if (!fs.existsSync(REPORTS_STORAGE_DIR)){
    fs.mkdirSync(REPORTS_STORAGE_DIR, { recursive: true });
}

const storage = multer.diskStorage({
  destination: function (req, file, cb) { cb(null, REPORTS_STORAGE_DIR); },
  filename: function (req, file, cb) { cb(null, `${Date.now()}_${file.fieldname}${path.extname(file.originalname)}`); }
});
const upload = multer({ storage: storage });

const initializeDB = async () => {
    try {
        await pool.query(`
            CREATE TABLE IF NOT EXISTS detections (
                id SERIAL PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                latitude VARCHAR(50),
                longitude VARCHAR(50),
                status VARCHAR(50),
                confidence_score DECIMAL
            )
        `);
        await pool.query(`
            ALTER TABLE detections 
            ADD COLUMN IF NOT EXISTS baseline_filepath TEXT,
            ADD COLUMN IF NOT EXISTS current_filepath TEXT,
            ADD COLUMN IF NOT EXISTS mask_filepath TEXT,
            ADD COLUMN IF NOT EXISTS anomaly_count INT DEFAULT 0,
            ADD COLUMN IF NOT EXISTS title VARCHAR(255)
        `);
        console.log("✅ Database verified: Archival and standard columns are ready.");
    } catch (err) {
        console.error("DB check warning:", err.message);
    }
};
initializeDB();

// ==========================================
// 1. REGISTRATION & LOGIN APIS
// ==========================================
app.post('/api/register', async (req, res) => {
    try {
        const { username, email, password, role } = req.body;
        const salt = await bcrypt.genSalt(10);
        const hashedPassword = await bcrypt.hash(password, salt);
        const newUser = await pool.query(
            "INSERT INTO users (username, email, password_hash, role) VALUES ($1, $2, $3, $4) RETURNING id, username, role",
            [username, email, hashedPassword, role]
        );
        res.json({ message: "User registered successfully!", user: newUser.rows[0] });
    } catch (err) {
        res.status(500).json({ error: "Server error or user already exists" });
    }
});

app.post('/api/login', async (req, res) => {
    try {
        const { email, password } = req.body;
        const userResult = await pool.query("SELECT * FROM users WHERE email = $1", [email]);
        if (userResult.rows.length === 0) return res.status(401).json({ error: "User not found!" });
        
        const user = userResult.rows[0];
        let isMatch = false;
        if (user.password_hash.startsWith('$2')) {
            isMatch = await bcrypt.compare(password, user.password_hash);
        } else {
            isMatch = (password === user.password_hash);
        }

        if (!isMatch) return res.status(401).json({ error: "Incorrect password!" });

        const token = jwt.sign({ id: user.id, role: user.role }, process.env.JWT_SECRET, { expiresIn: "1d" });

        res.json({ 
            message: "Login successful!", 
            token: token, 
            user: { id: user.id, username: user.username, role: user.role } 
        });
    } catch (err) {
        res.status(500).json({ error: "Server error during login" });
    }
});

// ==========================================
// 2. DASHBOARD DATA APIS
// ==========================================
app.get('/api/contacts', async (req, res) => {
    try {
        const contactsResult = await pool.query("SELECT * FROM contacts ORDER BY id ASC");
        res.json(contactsResult.rows);
    } catch (err) {
        res.json([]); 
    }
});

app.get('/api/reports', async (req, res) => {
    try {
        const reportsResult = await pool.query("SELECT * FROM detections ORDER BY created_at DESC");
        res.json(reportsResult.rows);
    } catch (err) {
        res.json([]); 
    }
});

// ==========================================
// 3. ARCHIVING, DELETING & FORENSIC PDF APIS
// ==========================================
app.post('/api/save-report', upload.fields([
  { name: 'baseline', maxCount: 1 },
  { name: 'current', maxCount: 1 },
  { name: 'mask', maxCount: 1 }
]), async (req, res) => {
    if (!req.files || !req.files.baseline || !req.files.current || !req.files.mask) {
      return res.status(400).json({ error: 'Missing visual evidence files.' });
    }
    try {
        const anomalyCount = parseInt(req.body.anomaly_count) || 0;
        const title = req.body.report_title || "Sector Scan GPS: 23.7957, 86.4304";
        const status = anomalyCount > 10000 ? 'Critical' : 'Elevated';
        const confidenceScore = Math.max(0.15, 1 - (anomalyCount / 100000));

        const baselinePath = path.relative(__dirname, req.files.baseline[0].path);
        const currentPath = path.relative(__dirname, req.files.current[0].path);
        const maskPath = path.relative(__dirname, req.files.mask[0].path);

        const query = `
            INSERT INTO detections (title, baseline_filepath, current_filepath, mask_filepath, anomaly_count, latitude, longitude, status, confidence_score)
            VALUES ($1, $2, $3, $4, $5, '23.7957', '86.4304', $6, $7)
        `;
        await pool.query(query, [title, baselinePath, currentPath, maskPath, anomalyCount, status, confidenceScore]);

        res.status(200).json({ message: 'Archive saved successfully.' });
    } catch (error) {
        res.status(500).json({ error: 'Failed to archive report.' });
    }
});

app.delete('/api/reports/:id', async (req, res) => {
    const { id } = req.params;
    try {
        const selectResult = await pool.query("SELECT * FROM detections WHERE id = $1", [id]);
        if (selectResult.rows.length === 0) return res.status(404).json({ error: "Report not found" });
        const report = selectResult.rows[0];

        await pool.query("DELETE FROM detections WHERE id = $1", [id]);

        const filesToDelete = [report.baseline_filepath, report.current_filepath, report.mask_filepath];
        filesToDelete.forEach(filePath => {
            if (filePath) {
                const fullPath = path.resolve(__dirname, filePath);
                if (fs.existsSync(fullPath)) fs.unlinkSync(fullPath); 
            }
        });

        res.json({ message: "Record and physical files completely deleted." });
    } catch (err) {
        res.status(500).json({ error: "Server error during deletion" });
    }
});

app.get('/api/download-report/:id', async (req, res) => {
    const reportId = req.params.id;
    try {
        const result = await pool.query('SELECT * FROM detections WHERE id = $1', [reportId]);
        if (result.rows.length === 0) return res.status(404).send('Report not found.');

        const reportData = result.rows[0];
        if (!reportData.baseline_filepath) return res.status(400).send('This report lacks visual files for PDF generation.');

        const doc = new PDFDocument({ size: 'letter', orientation: 'portrait' });
        const filename = `CTMNet_Report_${reportData.id}.pdf`;
        
        res.setHeader('Content-disposition', `attachment; filename="${filename}"`);
        res.setHeader('Content-type', 'application/pdf');

        doc.pipe(res);

        doc.fontSize(24).font('Helvetica-Bold').text('Topographical Anomaly Report', 0, 50, { align: 'center', underline: true });
        
        doc.fontSize(10).font('Helvetica');
        doc.text(`DATE GENERATED: ${new Date(reportData.created_at).toLocaleString()}`, 50, 100, { align: 'right', width: 500 });
        doc.text(`ARCHIVE ID: ${reportData.id}`, 50, 115, { align: 'right', width: 500 });

        doc.lineWidth(1).rect(50, 140, 500, 60).fill('#f0f0f0');
        doc.rect(50, 140, 500, 60).stroke('#333333');
        
        doc.fillColor('#000').fontSize(14).font('Helvetica-Bold').text('ANALYSIS SUMMARY', 65, 160);
        doc.fontSize(12).font('Helvetica').text(`TOTAL ANOMALY PIXELS: ${reportData.anomaly_count}`, 280, 162);

        doc.fontSize(12).font('Helvetica-Bold').text('ANALYSIS FINDINGS', 50, 230);
        doc.fontSize(10).font('Helvetica').text(
            `A definitive mathematical fingerprint of ${reportData.anomaly_count} pixels was mapped as unauthorized topographical change for Sector GPS ${reportData.latitude}, ${reportData.longitude}.`, 
            50, 250, { width: 500 }
        );

        try {
            const baselineBuffer = fs.readFileSync(path.resolve(__dirname, reportData.baseline_filepath));
            const currentBuffer = fs.readFileSync(path.resolve(__dirname, reportData.current_filepath));
            const maskBuffer = fs.readFileSync(path.resolve(__dirname, reportData.mask_filepath));

            doc.fontSize(12).font('Helvetica-Bold').text('Visual Evidence', 50, 300);

            doc.fontSize(8).font('Helvetica-Bold').text('BASELINE (T1)', 70, 320);
            doc.image(baselineBuffer, 70, 335, { width: 220, height: 220 }); 
            doc.lineWidth(1).rect(70, 335, 220, 220).stroke('#333333');

            doc.fontSize(8).font('Helvetica-Bold').text('CURRENT STATE (T2)', 320, 320);
            doc.image(currentBuffer, 320, 335, { width: 220, height: 220 });
            doc.lineWidth(1).rect(320, 335, 220, 220).stroke('#333333');
            
            const assemblyX = 130;
            const assemblyY = 590; 
            
            doc.fontSize(12).font('Helvetica-Bold').text('Anomaly Footprint Mapping', 50, assemblyY - 20);
            doc.image(currentBuffer, assemblyX, assemblyY, { width: 350, height: 350 });
            
            doc.save();
            doc.opacity(0.8);
            doc.image(maskBuffer, assemblyX, assemblyY, { width: 350, height: 350 });
            doc.restore();

            doc.lineWidth(2).rect(assemblyX, assemblyY, 350, 350).stroke('#db8a55');

        } catch (fileError) {
            console.error('Error reading image files:', fileError);
            doc.fillColor('red').text('ERROR: Visual files missing from server storage.', 50, 320);
        }

        doc.end();

    } catch (error) {
        console.error('Backend PDF error:', error);
        res.status(500).send('Server error during PDF generation.');
    }
});

// ==========================================
// 4. DISPATCH ALERT API (Nodemailer)
// ==========================================
const transporter = nodemailer.createTransport({
    service: 'gmail', 
    auth: {
        user: process.env.EMAIL_USER,
        pass: process.env.EMAIL_PASS
    }
});

app.post('/api/dispatch-police', async (req, res) => {
    const { reportId } = req.body;
    try {
        const result = await pool.query('SELECT * FROM detections WHERE id = $1', [reportId]);
        if (result.rows.length === 0) return res.status(404).json({ error: "Report not found" });

        const report = result.rows[0];

        const mailOptions = {
            from: `"CTMNet Surveillance System" <${process.env.EMAIL_USER}>`,
            to: process.env.POLICE_EMAIL,
            subject: `URGENT: Illicit Mining Detected - ${report.title}`,
            html: `
                <div style="font-family: Arial, sans-serif; padding: 20px; border: 1px solid #e74c3c; border-radius: 5px;">
                    <h2 style="color: #e74c3c; border-bottom: 2px solid #e74c3c; padding-bottom: 10px;">🚨 CRITICAL FORENSIC ALERT 🚨</h2>
                    <p><strong>To:</strong> Local Law Enforcement / Mining Inspectorate</p>
                    <p>Be advised, the CTMNet Automated Engine has detected unauthorized topographical disruption indicative of illicit mining activity.</p>
                    <h3>Incident Details:</h3>
                    <ul>
                        <li><strong>Archive ID:</strong> ${report.id}</li>
                        <li><strong>Location:</strong> GPS ${report.latitude}, ${report.longitude}</li>
                        <li><strong>Severity Status:</strong> ${report.status} (${(report.confidence_score * 100).toFixed(0)}% Confidence)</li>
                        <li><strong>Estimated Excavation Footprint:</strong> ${report.anomaly_count} pixels</li>
                        <li><strong>Detection Timestamp:</strong> ${new Date(report.created_at).toLocaleString()}</li>
                    </ul>
                    <p style="background-color: #f8f9fa; padding: 15px; border-left: 4px solid #d38c56;">
                        <em>Please log into the Secure Central Dispatch Portal to view visual evidence, baseline comparisons, and to download the legally auditable PDF report.</em>
                    </p>
                </div>
            `
        };

        await transporter.sendMail(mailOptions);
        res.status(200).json({ message: "Alert dispatched successfully." });

    } catch (error) {
        console.error("Nodemailer error:", error);
        res.status(500).json({ error: "Failed to dispatch email." });
    }
});

const PORT = process.env.PORT || 5000;
app.listen(PORT, () => console.log(`🚀 Secure Server is actively running on http://localhost:${PORT}`));