document.addEventListener('DOMContentLoaded', () => {
    const categoryList = document.getElementById('category-list');
    const newsContainer = document.getElementById('news-container');
    const pageTitle = document.getElementById('page-title');
    const searchInput = document.getElementById('search-input');

    let currentNewsData = [];

    // Initial load
    fetchNews('all');

    // Category click handler
    categoryList.addEventListener('click', (e) => {
        const li = e.target.closest('li');
        if (!li) return;

        // Update active class
        document.querySelectorAll('.sidebar li').forEach(el => el.classList.remove('active'));
        li.classList.add('active');

        const category = li.getAttribute('data-category');
        const categoryName = li.textContent.trim();

        pageTitle.textContent = categoryName;
        fetchNews(category);
    });

    // Search functionality
    searchInput.addEventListener('input', (e) => {
        const searchTerm = e.target.value.toLowerCase();
        if (!currentNewsData.length) return;

        const filteredNews = currentNewsData.filter(news =>
            news.title.toLowerCase().includes(searchTerm) ||
            news.content.toLowerCase().includes(searchTerm)
        );

        renderNews(filteredNews);
    });

    async function fetchNews(category) {
        showLoading();

        try {
            const response = await fetch(`/news?category=${category}`);
            const result = await response.json();

            if (result.success && result.data) {
                currentNewsData = result.data;
                renderNews(currentNewsData);
            } else {
                showError('Failed to fetch news. Please try again.');
            }
        } catch (error) {
            console.error('Error:', error);
            showError('An error occurred while fetching news.');
        }
    }

    function renderNews(newsItems) {
        newsContainer.innerHTML = '';

        if (newsItems.length === 0) {
            newsContainer.innerHTML = '<div class="no-results">No news found.</div>';
            return;
        }

        newsItems.forEach(item => {
            const card = document.createElement('div');
            card.className = 'news-card';

            card.innerHTML = `
                <div class="card-image">
                    <img src="${item.imageUrl}" alt="${item.title}" onerror="this.src='https://via.placeholder.com/300x200?text=No+Image'">
                </div>
                <div class="card-content">
                    <h3>${item.title}</h3>
                    <div class="meta-info">
                        <span class="author">By ${item.author}</span>
                        <span class="date">${item.date}</span>
                    </div>
                    <p class="description">${item.content}</p>
                    <a href="${item.readMoreUrl}" target="_blank" class="read-more">Read More <i class="fas fa-external-link-alt"></i></a>
                </div>
            `;

            newsContainer.appendChild(card);
        });
    }

    function showLoading() {
        newsContainer.innerHTML = `
            <div class="loading">
                <div class="spinner"></div>
                <p>Fetching latest news...</p>
            </div>
        `;
    }

    function showError(message) {
        newsContainer.innerHTML = `<div class="error-message">${message}</div>`;
    }
});
