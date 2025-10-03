const API_BASE_URL = 'http://localhost:8000';

export const fetchCommandes = async () => {
    const token = localStorage.getItem('access_token');
    const response = await fetch(`${API_BASE_URL}/mes-commandes/`, {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${token}`,
        }
    });
    const data = await response.json();
    return data;
}