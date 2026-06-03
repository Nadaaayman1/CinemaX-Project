document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');

    loginForm.addEventListener('submit', function(e) {
        e.preventDefault();

        const email = document.getElementById('email').value.trim();
        const password = document.getElementById('password').value;

        if (!email || !password) {
            alert('Please fill in all fields');
            return;
        }

        fetch('http://127.0.0.1:8000/api/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                email: email,
                password: password
            }),
        })
        .then(response => {
            if (!response.ok) {
                return response.json().then(err => { throw new Error(err.detail || 'Login failed') });
            }
            return response.json();
        })
        .then(data => {
            localStorage.setItem('token', data.access_token);
            return fetch('http://127.0.0.1:8000/api/auth/me', {
                headers: {
                    'Authorization': `Bearer ${data.access_token}`
                }
            });
        })
        .then(response => response.json())
        .then(user => {
            localStorage.setItem('currentUser', JSON.stringify(user));
            alert(`Welcome back, ${user.name}!`);
            window.location.href = 'index.html';
        })
        .catch(error => {
            console.error('Error:', error);
            alert(error.message);
        });
    });
});
async function sendOTP() {
    const email = document.getElementById('resetEmail').value;
    await fetch('http://127.0.0.1:8000/api/auth/send-otp', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ email })
    });
    alert("OTP sent to your console (check backend terminal)!");
}

async function verifyAndReset() {
    const email = document.getElementById('resetEmail').value;
    const otp = document.getElementById('otpCode').value;
    const new_password = document.getElementById('newPassword').value;

    const response = await fetch('http://127.0.0.1:8000/api/auth/verify-reset', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ email, otp, new_password })
    });
    
    if (response.ok) alert("Password reset successful!");
    else alert("Invalid OTP!");
}