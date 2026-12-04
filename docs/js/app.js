// При локальном тестировании сервер работает по этому адресу.
// Позже мы поменяем его на адрес из Render.
const API_URL = 'https://news-portal-6zkk.onrender.com/api';

// --- ЛОГИКА ДЛЯ ГЛАВНОЙ СТРАНИЦЫ (index.html) ---
async function loadNews() {
    const grid = document.getElementById('news-grid');
    if (!grid) return; // Если мы не на главной странице, выходим

    try {
        grid.innerHTML = '<p>Загрузка новостей...</p>';
        const response = await fetch(`${API_URL}/news`);
        if (!response.ok) throw new Error('Ошибка сервера');
        
        const news = await response.json();
        grid.innerHTML = '';
        
        if (news.length === 0) {
            grid.innerHTML = '<p>Новостей пока нет.</p>';
            return;
        }

        news.forEach(item => {
            // Обрезаем текст, чтобы карточки были одинаковыми
            const shortContent = item.content.length > 100 ? item.content.substring(0, 100) + '...' : item.content;
            
            const card = document.createElement('div');
            card.className = 'news-card';
            card.innerHTML = `
                <span class="category">${item.category}</span>
                <h3>${item.title}</h3>
                <div class="date">${item.date}</div>
                <p>${shortContent}</p>
                <a href="news.html?id=${item.id}" class="btn">Читать далее</a>
            `;
            grid.appendChild(card);
        });
    } catch (error) {
        grid.innerHTML = `<p style="color:red">Ошибка загрузки: ${error.message}. Убедитесь, что сервер запущен.</p>`;
    }
}

// --- ЛОГИКА ДЛЯ СТРАНИЦЫ ОДНОЙ НОВОСТИ (news.html) ---
async function loadSingleNews() {
    const article = document.getElementById('article-container');
    if (!article) return;

    const urlParams = new URLSearchParams(window.location.search);
    const newsId = urlParams.get('id');

    if (!newsId) {
        article.innerHTML = '<p>Новость не найдена</p>';
        return;
    }

    try {
        const response = await fetch(`${API_URL}/news/${newsId}`);
        if (!response.ok) throw new Error('Ошибка сервера');
        const item = await response.json();

        article.innerHTML = `
            <span class="category" style="margin-bottom:15px;">${item.category}</span>
            <h1>${item.title}</h1>
            <div class="date" style="margin-bottom:20px; color:#888;">${item.date}</div>
            <div style="line-height: 1.8; font-size: 1.1rem;">${item.content}</div>
            <br><br>
            <a href="index.html" class="btn">← Назад к новостям</a>
        `;
    } catch (error) {
        article.innerHTML = `<p style="color:red">Ошибка: ${error.message}</p>`;
    }
}

// --- ЛОГИКА ДЛЯ СТРАНИЦЫ ДОБАВЛЕНИЯ (admin.html) ---
async function loadCategories() {
    const select = document.getElementById('category');
    if (!select) return;
    try {
        const response = await fetch(`${API_URL}/categories`);
        const categories = await response.json();
        categories.forEach(cat => {
            const option = document.createElement('option');
            option.value = cat.id;
            option.textContent = cat.name;
            select.appendChild(option);
        });
    } catch (error) {
        console.error("Ошибка загрузки категорий", error);
    }
}

const form = document.getElementById('add-news-form');
if (form) {
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const alertBox = document.getElementById('alert');
        const title = document.getElementById('title').value;
        const category_id = document.getElementById('category').value;
        const content = document.getElementById('content').value;

        // Валидация данных
        if (title.length < 5) {
            alertBox.className = 'alert error';
            alertBox.style.display = 'block';
            alertBox.textContent = 'Заголовок должен содержать минимум 5 символов!';
            return;
        }

        try {
            const response = await fetch(`${API_URL}/news`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ title, content, category_id })
            });

            if (!response.ok) throw new Error('Ошибка при сохранении');

            alertBox.className = 'alert success';
            alertBox.style.display = 'block';
            alertBox.textContent = 'Новость успешно добавлена!';
            form.reset();
            
            setTimeout(() => alertBox.style.display = 'none', 3000);
        } catch (error) {
            alertBox.className = 'alert error';
            alertBox.style.display = 'block';
            alertBox.textContent = error.message;
        }
    });
}

// Запускаем нужные функции при загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
    loadNews();
    loadSingleNews();
    loadCategories();
});