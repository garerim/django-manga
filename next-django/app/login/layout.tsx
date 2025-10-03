"use client"

import { redirect } from 'next/navigation';
import React, { useEffect } from 'react';

export default function LoginLayout({ children }: { children: React.ReactNode }) {
  
    useEffect(() => {
        // Vérifier si l'utilisateur est connecté
        const accessToken = localStorage.getItem('access_token');
        if (accessToken) {
            redirect('/manga');
        }
    }, []);
  
    return (
    <div>{children}</div>
  )
}
