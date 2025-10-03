// utils/auth.ts
export const API_BASE_URL = 'http://localhost:8000'; // Votre URL Django

export interface LoginData {
  username: string;
  password: string;
}

// Fonction de connexion
export async function login(loginData: LoginData): Promise<{ success: boolean; token?: string; error?: string }> {
  try {
    
    const body = JSON.stringify({
      username: loginData.username,
      password: loginData.password,
    });

    const response = await fetch(`${API_BASE_URL}/connexion/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: body,
    });

    if (response.ok) {
        const token = (await response.json()).access;
        localStorage.setItem('access_token', token);
      
      return { success: true, token };
    } else {
      const errorText = await response.text();
      return { success: false, error: 'Erreur de connexion' };
    }
  } catch (error) {
    console.error('Erreur lors de la connexion:', error);
    return { success: false, error: 'Erreur de connexion' };
  }
}