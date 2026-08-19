import React, { useRef } from 'react';
import html2pdf from 'html2pdf.js';

export default function ReportPanel({ baselineImg, currentImg, maskImg, anomalyCount }) {
  // This ref points to the actual report layout so the PDF library knows what to capture
  const reportRef = useRef();

  const handleDownloadPdf = () => {
    const element = reportRef.current;
    
    // Configure the PDF settings
    const opt = {
      margin:       0.5,
      filename:     `CTMNet_Terrain_Report_${new Date().toISOString().split('T')[0]}.pdf`,
      image:        { type: 'jpeg', quality: 0.98 },
      html2canvas:  { scale: 2, useCORS: true }, // scale: 2 ensures high-res images
      jsPDF:        { unit: 'in', format: 'letter', orientation: 'portrait' }
    };

    // Generate and download the PDF
    html2pdf().set(opt).from(element).save();
  };

  // If no scan data exists yet, show a placeholder
  if (!maskImg) {
    return (
      <div className="flex items-center justify-center h-full text-gray-400">
        <p>No reports available. Please run a terrain scan from the Home panel first.</p>
      </div>
    );
  }

  // Calculate severity based on the number of anomalous pixels
  const severity = anomalyCount > 10000 ? 'CRITICAL' : anomalyCount > 1000 ? 'ELEVATED' : 'LOW';
  const severityColor = severity === 'CRITICAL' ? 'text-red-600' : severity === 'ELEVATED' ? 'text-orange-500' : 'text-green-500';

  return (
    <div className="p-8 flex flex-col items-center">
      {/* Download Button */}
      <div className="w-full max-w-4xl flex justify-end mb-4">
        <button 
          onClick={handleDownloadPdf}
          className="bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded shadow"
        >
          📄 Download PDF
        </button>
      </div>

      {/* --- THE OFFICIAL REPORT (This is what gets turned into a PDF) --- */}
      <div 
        ref={reportRef} 
        className="bg-white text-black p-10 shadow-2xl w-full max-w-4xl rounded border border-gray-300"
      >
        {/* Header */}
        <div className="border-b-4 border-gray-800 pb-4 mb-6 flex justify-between items-end">
          <div>
            <h1 className="text-3xl font-black uppercase tracking-wider">Topographical Anomaly Report</h1>
            <p className="text-sm font-semibold text-gray-600 tracking-widest">CTMNet Automated Analysis Engine</p>
          </div>
          <div className="text-right text-sm">
            <p><strong>Date Generated:</strong> {new Date().toLocaleString()}</p>
            <p><strong>Analyst ID:</strong> AUTO-SYS-99</p>
            <p><strong>Target Zone:</strong> Coordinates Pending</p>
          </div>
        </div>

        {/* Data Summary Section */}
        <div className="bg-gray-100 p-4 rounded mb-6 flex justify-between">
          <div>
            <p className="text-sm uppercase font-bold text-gray-500">Total Anomaly Pixels</p>
            <p className="text-2xl font-black">{anomalyCount}</p>
          </div>
          <div className="text-right">
            <p className="text-sm uppercase font-bold text-gray-500">Disruption Severity</p>
            <p className={`text-2xl font-black ${severityColor}`}>{severity}</p>
          </div>
        </div>

        {/* Analysis Details */}
        <div className="mb-6">
          <h2 className="text-lg font-bold border-b border-gray-300 mb-4 pb-2">Analysis Findings</h2>
          <p className="text-sm leading-relaxed text-gray-700">
            The CTMNet deep learning architecture has completed a comparative analysis between the provided baseline imagery and the current target imagery. 
            The system detected <strong>{anomalyCount}</strong> pixels of unauthorized or significant topographical disruption. 
            The neon green overlay in the results section below maps the exact mathematical footprint of the excavated areas. 
            Field verification is highly recommended based on this {severity.toLowerCase()} severity alert.
          </p>
        </div>

        {/* Image Grid */}
        <h2 className="text-lg font-bold border-b border-gray-300 mb-4 pb-2">Visual Evidence</h2>
        <div className="grid grid-cols-2 gap-6 mb-6">
          <div>
            <p className="text-xs font-bold text-gray-500 mb-1 uppercase">Baseline (T1)</p>
            <img src={baselineImg} alt="Baseline" className="w-full h-auto border border-gray-300 shadow-sm" />
          </div>
          <div>
            <p className="text-xs font-bold text-gray-500 mb-1 uppercase">Current State (T2)</p>
            <img src={currentImg} alt="Current" className="w-full h-auto border border-gray-300 shadow-sm" />
          </div>
        </div>

        {/* Final Mask Result */}
        <div className="mb-6">
           <p className="text-xs font-bold text-gray-500 mb-1 uppercase">AI Anomaly Mask</p>
           {/* We stack the current image and the transparent green mask on top of each other */}
           <div className="relative w-full border border-gray-300 shadow-sm overflow-hidden">
             <img src={currentImg} alt="Base" className="w-full h-auto" />
             <img src={maskImg} alt="Mask" className="absolute top-0 left-0 w-full h-full opacity-80" />
           </div>
        </div>

        {/* Footer */}
        <div className="mt-12 text-center text-xs text-gray-400 border-t border-gray-200 pt-4">
          <p>CONFIDENTIAL DOCUMENT. Unauthorized distribution is prohibited.</p>
          <p>Generated by React Dashboard & PyTorch Intelligence.</p>
        </div>
      </div>
    </div>
  );
}