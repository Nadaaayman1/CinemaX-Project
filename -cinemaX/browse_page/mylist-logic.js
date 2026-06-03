let myWatchlist = [];

async function fetchWatchlist() {
    const token = localStorage.getItem('token');
    if (!token) {
        alert('Please login to view your watchlist');
        window.location.href = 'login.html';
        return;
    }

    try {
        const response = await fetch('http://127.0.0.1:8000/api/watchlist', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (response.ok) {
            myWatchlist = await response.json();
            renderMyList();
        } else if (response.status === 401) {
            localStorage.removeItem('token');
            localStorage.removeItem('currentUser');
            window.location.href = 'login.html';
        }
    } catch (error) {
        console.error('Error fetching watchlist:', error);
    }
}

function renderMyList() {
    const grid = document.getElementById('movies-grid');
    const emptyState = document.getElementById('empty-state');
    const counter = document.getElementById('current-count');

    if (counter) {
        counter.innerText = myWatchlist.length;
    }
    
    if (myWatchlist.length === 0) {
        grid.innerHTML = "";
        emptyState.classList.remove('d-none');
        return;
    }

    emptyState.classList.add('d-none');

    grid.innerHTML = myWatchlist.map(movie => `
        <div class="col-xl-3 col-lg-4 col-md-6">
            <div class="movie-card-new">
                <img src="${movie.poster}" class="poster-img" alt="${movie.title}">
                <div class="card-body-new">
                    <div class="movie-title-new">${movie.title}</div>
                    <button class="btn-details-new" onclick="viewDetails(${movie.id})">
                       Details
                    </button>
                    <button class="btn-remove-new" onclick="removeItem(${movie.id})">
                        <i class="bi bi-trash"></i> Remove
                    </button>
                </div>
            </div>
        </div>
    `).join('');
}

async function removeItem(id) {
    const token = localStorage.getItem('token');
    try {
        const response = await fetch(`http://127.0.0.1:8000/api/watchlist/${id}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (response.ok) {
            fetchWatchlist();
        }
    } catch (error) {
        console.error('Error removing from watchlist:', error);
    }
}

function updateAuthStatus() {
    const currentUser = JSON.parse(localStorage.getItem('currentUser'));
    const navContainer = document.querySelector('.d-flex.align-items-center.gap-4');

    if (currentUser) {
        navContainer.innerHTML = `
            <div class="profile-info">
                <span class="welcome-text">Welcome, ${currentUser.name}!</span>
                <button class="logout-btn" onclick="logout()">Logout</button>
            </div>
            ${currentUser.subscription_status !== 'premium' ? '<a href="plans.html" class="btn-upgrade-nav">UPGRADE PLAN</a>' : ''}
        `;
    } else {
        navContainer.innerHTML = `
            <a href="login.html" class="nav-link-item text-decoration-none">
                <i class="bi bi-person-circle"></i>
                <span>Login</span>
            </a>
            <a href="signup.html" class="nav-link-item text-decoration-none">
                <i class="bi bi-person-plus"></i>
                <span>Sign Up</span>
            </a>
            <a href="plans.html" class="btn-upgrade-nav">UPGRADE PLAN</a>
        `;
    }
}

function logout() {
    localStorage.removeItem('currentUser');
    localStorage.removeItem('token');
    updateAuthStatus();
    alert('Logged out successfully');
    window.location.href = 'index.html';
}

document.addEventListener('DOMContentLoaded', function() {
    fetchWatchlist();
    updateAuthStatus();
});

function viewDetails(id) {
    const movie = myWatchlist.find(m => m.id === id);
    localStorage.setItem('selectedMovie', JSON.stringify(movie));
    window.location.href = 'details.html';
}
