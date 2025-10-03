const API_BASE_URL = 'http://localhost:8000';

export const fetchPanier = async () => {
    const token = localStorage.getItem('access_token');
    const response = await fetch(`${API_BASE_URL}/panier/`, {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${token}`,
        }
    });
    const data = await response.json();
    return data;
}

export const addToPanier = async (tomeId: string) => {
    const token = localStorage.getItem('access_token');
    const response = await fetch(`${API_BASE_URL}/panier/ajouter/${tomeId}/`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${token}`,
        }
    });
    const data = await response.json();
    return data;
}

export const removeFromPanier = async (tomeId: number) => {
    const token = localStorage.getItem('access_token');
    const response = await fetch(`${API_BASE_URL}/panier/retirer/${tomeId}/`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
        }
    });
    const data = await response.json();
    return data;
}

export const updatePanierItem = async (tomeId: number, quantite: number) => {
    const token = localStorage.getItem('access_token');
    const response = await fetch(`${API_BASE_URL}/panier/modifier-quantite/${tomeId}/`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            quantite: quantite
        })
    });
    const data = await response.json();
    return data;
}

export const commanderPanier = async () => {
    const token = localStorage.getItem('access_token');
    const response = await fetch(`${API_BASE_URL}/panier/commander/`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${token}`,
        }
    });
    const data = await response.json();
    return data;
}
