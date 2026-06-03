document.addEventListener('DOMContentLoaded', function () {
    const selectedMovie = JSON.parse(localStorage.getItem('selectedMovie'));

    if (selectedMovie) {
        document.getElementById('title').innerText = selectedMovie.title;
        document.getElementById('desc').innerText = selectedMovie.description || "No description available for this movie.";
        document.getElementById('year').innerText = selectedMovie.year || "2024";
        document.getElementById('rating').innerText = (selectedMovie.rating || "4.5") + "/5 Match";

        const posterPath = selectedMovie.poster;
        const bgElement = document.getElementById('bg');
        if (posterPath) {
            bgElement.style.backgroundImage = `url('${posterPath}')`;
        }

        document.getElementById('subscribeBtn').addEventListener('click', function() {
            const currentUser = JSON.parse(localStorage.getItem('currentUser'));
            if (!currentUser) {
                alert('Please login to subscribe');
                window.location.href = 'login.html';
                return;
            }
            if (currentUser.subscription_status === 'premium') {
                alert('You are already a premium subscriber!');
                return;
            }
            window.location.href = 'plans.html';
        });

    } else {
        window.location.href = "index.html";
    }
});
