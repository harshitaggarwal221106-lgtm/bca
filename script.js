const movieInput = document.getElementById("movieInput");
const recommendBtn = document.getElementById("recommendBtn");
const resultsDiv = document.getElementById("results");
const statusMessage = document.getElementById("statusMessage");

const recommendEndpoint = "/.netlify/functions/recommend";

function showMessage(message) {
    resultsDiv.innerHTML = `<div class="empty-state">${message}</div>`;
}

function createMovieCard(movie) {
    return `
        <div class="movie-card">
            <h3>${movie.title}</h3>
            <p><strong>Genres:</strong> ${movie.genres}</p>
            <p><strong>Rating:</strong> ${movie.rating}</p>
            <span class="badge">Similarity Score: ${movie.similarity}</span>
        </div>
    `;
}

async function getRecommendations() {
    const movieName = movieInput.value.trim();

    if (!movieName) {
        statusMessage.textContent = "Please enter a movie name first.";
        showMessage("Movie name is required.");
        return;
    }

    statusMessage.textContent = "Loading recommendations...";
    showMessage("Fetching movie suggestions...");

    try {
        const response = await fetch(recommendEndpoint, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ movie_name: movieName })
        });

        const data = await response.json();

        if (!response.ok) {
            statusMessage.textContent = "Could not get recommendations.";
            showMessage(data.error || "Something went wrong.");
            return;
        }

        statusMessage.textContent = `Showing recommendations for "${data.movie}"`;
        resultsDiv.innerHTML = data.recommendations
            .map((movie) => createMovieCard(movie))
            .join("");
    } catch (error) {
        statusMessage.textContent = "Server connection failed.";
        showMessage("Unable to connect to the Netlify function. Please try again.");
    }
}

recommendBtn.addEventListener("click", getRecommendations);

movieInput.addEventListener("keypress", (event) => {
    if (event.key === "Enter") {
        getRecommendations();
    }
});

showMessage("Your recommendations will appear here.");
