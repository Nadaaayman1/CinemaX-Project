document.addEventListener('DOMContentLoaded', function() {
    const startPremiumBtn = document.getElementById('startPremiumBtn');
    
    if (startPremiumBtn) {
        startPremiumBtn.addEventListener('click', async function(e) {
            e.preventDefault();
            
            const token = localStorage.getItem('token');
            if (!token) {
                alert('Please login to subscribe');
                window.location.href = 'login.html';
                return;
            }

            try {
                const response = await fetch('http://127.0.0.1:8000/api/payment/create-checkout-session', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    },
                    body: JSON.stringify({
                        success_url: window.location.origin + '/browse_page/index.html?success=true',
                        cancel_url: window.location.origin + '/browse_page/plans.html'
                    })
                });

                if (response.ok) {
                    const data = await response.json();
                    window.location.href = data.url;
                } else {
                    const err = await response.json();
                    alert(err.detail || 'Failed to initiate checkout');
                }
            } catch (error) {
                console.error('Error creating checkout session:', error);
                alert('An error occurred. Please try again.');
            }
        });
    }
});
