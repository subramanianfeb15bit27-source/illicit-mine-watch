import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import './Login.css';
import bgImage from '../assets/background.jpg'; 
import { API_URL } from '../config'; // <-- IMPORTED THE IP CONFIG

const Login = () => {
    // 1. Setup the tools to remember what the user types and to navigate pages
    const navigate = useNavigate();
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [role, setRole] = useState('Field Ranger');

    // 2. The function that runs when they click the "LOGIN" button
    const handleLogin = async (e) => {
        e.preventDefault(); // Stops the page from refreshing
        
        try {
            // Send the login details to the Node.js backend using your dynamic IP
            const response = await axios.post(`${API_URL}/api/login`, {
                email: email,
                password: password
            });

            // If the backend says "Yes, the password is correct!"
            if (response.data.token) {
                console.log("Login Success!", response.data.user);
                
                // Save the digital ID badge securely in the browser
                localStorage.setItem('token', response.data.token);
                
                // Save the Role so Dashboard knows what to lock/unlock
                localStorage.setItem('userRole', response.data.user.role);
                
                // Save the Username so Dashboard can display it
                localStorage.setItem('userName', response.data.user.username); 
                
                // Teleport the user to the Dashboard
                navigate('/dashboard');
            }
        } catch (error) {
            // If the backend says "Wrong password" or the server is off
            console.error("Login error:", error);
            alert("Login Failed: Please check your email and password, or make sure your Node.js server is running.");
        }
    };

    return (
        <div 
            className="login-background" 
            style={{ backgroundImage: `linear-gradient(rgba(0, 0, 0, 0.3), rgba(0, 0, 0, 0.3)), url(${bgImage})` }}
        >
            {/* --- BRAND TITLE --- */}
            <h1 className="brand-title">Illicit Mine Watch</h1>

            <div className="login-container">
                <h2>SYSTEM LOGIN</h2>
                <p className="subtitle">ILLEGAL MINING DETECTION SYSTEM ACCESS</p>
                
                {/* Notice that onSubmit triggers our handleLogin function above! */}
                <form onSubmit={handleLogin}>
                    <input 
                        type="text" 
                        placeholder="Enter Username/Email" 
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        required
                    />
                    
                    <input 
                        type="password" 
                        placeholder="Enter Password" 
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        required
                    />
                    
                    <select value={role} onChange={(e) => setRole(e.target.value)}>
                        <option value="Field Ranger">Select Role: Field Ranger</option>
                        <option value="Chief Inspector">Select Role: Chief Inspector</option>
                    </select>

                    <button type="submit" className="login-btn">LOGIN</button>
                    <button type="button" className="forgot-btn">FORGOT PASSWORD?</button>
                </form>
            </div>
        </div>
    );
};

export default Login;