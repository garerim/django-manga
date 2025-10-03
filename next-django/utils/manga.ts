const API_BASE_URL = 'http://localhost:8000';

export const fetchMangas = async (search?: string, minTomes?: number) => {
    const token = localStorage.getItem('access_token');
    let url = `${API_BASE_URL}/home/recherche`;
    if (search) {
        url += `?search=${search}`;
    }
    if (minTomes) {
        if (search) {
            url += `&`;
        } else {
            url += `?`;
        }
        url += `min_tomes=${minTomes}`;
    }
    const response = await fetch(url, {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
        }
    });
    const data = await response.json();
    return data;
}

export const fetchMangaDetail = async (manga: string, page: number = 1, limit: number = 10) => {
    console.log(manga, page, limit);
    const token = localStorage.getItem('access_token');
    const response = await fetch(`${API_BASE_URL}/home/manga/${manga}?page=${page}&page_size=${limit}`, {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${token}`,
        }
    });
    const data = await response.json();
    return data;
}