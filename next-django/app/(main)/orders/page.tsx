"use client"

import { fetchCommandes } from '@/utils/commandes';
import React from 'react'
import { useEffect, useState } from 'react';
import OrderItem from '@/components/order-item';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Package, ShoppingBag, Calendar, Euro } from 'lucide-react';

interface Commande {
    id: number;
    date_commande: string;
    statut: string;
    total_prix: number;
    total_tomes: number;
    items: {
        id: number;
        quantite: number;
        tome: {
            id: number;
            numero: number;
            manga_nom: string;
            image_url: string | null;
        };
        prix_unitaire: number;
        prix_total: number;
    }[];
}

export default function OrdersPage() {
    const [commandes, setCommandes] = useState<Commande[]>([]);
    const [loading, setLoading] = useState(true);

    const loadCommandes = async () => {
        try {
            const data = await fetchCommandes();
            console.log('Commandes reçues:', data);
            
            // Vérifier si les données sont un tableau ou un objet avec propriété commandes
            if (Array.isArray(data)) {
                setCommandes(data);
            } else if (data && Array.isArray(data.commandes)) {
                setCommandes(data.commandes);
            } else if (data && Array.isArray(data.orders)) {
                setCommandes(data.orders);
            } else {
                console.warn('Structure de données inattendue:', data);
                setCommandes([]);
            }
        } catch (error) {
            console.error('Erreur lors du chargement des commandes:', error);
            setCommandes([]);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadCommandes();
    }, []);

    if (loading) {
        return (
            <div className="container mx-auto p-6">
                <div className="flex items-center justify-center h-64">
                    <div className="text-lg">Chargement des commandes...</div>
                </div>
            </div>
        );
    }

    if (!commandes || commandes.length === 0) {
        return (
            <div className="container mx-auto p-6">
                <div className="flex flex-col items-center justify-center h-64 space-y-4">
                    <ShoppingBag className="h-16 w-16 text-muted-foreground" />
                    <h2 className="text-2xl font-bold">Aucune commande</h2>
                    <p className="text-muted-foreground">Vous n'avez pas encore passé de commande.</p>
                </div>
            </div>
        );
    }

    // Calculer les statistiques
    const totalCommandes = Array.isArray(commandes) ? commandes.length : 0;
    const totalDepense = Array.isArray(commandes) 
        ? commandes.reduce((sum, cmd) => sum + (cmd.total_prix || 0), 0)
        : 0;
    const commandesEnCours = Array.isArray(commandes) 
        ? commandes.filter(cmd => 
            ['en_attente', 'en_cours', 'expedie'].includes(cmd.statut?.toLowerCase())
          ).length
        : 0;

    return (
        <div className="container mx-auto p-6 space-y-6">
            <div className="flex items-center justify-between">
                <h1 className="text-3xl font-bold">Mes Commandes</h1>
                <div className="text-sm text-muted-foreground">
                    {totalCommandes} commande{totalCommandes > 1 ? 's' : ''}
                </div>
            </div>

            {/* Statistiques */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <Card>
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Total des commandes</CardTitle>
                        <Package className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{totalCommandes}</div>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Total dépensé</CardTitle>
                        <Euro className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{totalDepense}€</div>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">En cours</CardTitle>
                        <Calendar className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{commandesEnCours}</div>
                    </CardContent>
                </Card>
            </div>

            {/* Liste des commandes */}
            <div className="space-y-4">
                <h2 className="text-xl font-semibold">Historique des commandes</h2>
                <div className="grid gap-4">
                    {Array.isArray(commandes) && commandes.map((commande) => (
                        <OrderItem
                            key={commande.id}
                            order={commande}
                        />
                    ))}
                </div>
            </div>
        </div>
    );
}
