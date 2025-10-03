"use client"

import { commanderPanier, fetchPanier, removeFromPanier, updatePanierItem } from '@/utils/panier';
import React from 'react'
import { useEffect, useState } from 'react';
import CartItem from '@/components/cart-item';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { ShoppingCart, CreditCard } from 'lucide-react';

interface Panier {
    id: number;
    items: {
        id: number;
        quantite: number;
        tome: {
            id: number;
            titre: string;
            prix: number;
            image_url: string;
        };
        prix_unitaire: number;
        prix_total: number;
    }[];
    total_tomes: number;
    total_prix: number;
}

export default function CartPage() {
    const [panier, setPanier] = useState<Panier | null>(null);
    const [loading, setLoading] = useState(true);

    const loadPanier = async () => {
        try {
            const data = await fetchPanier();
            setPanier(data.panier);
        } catch (error) {
            console.error('Erreur lors du chargement du panier:', error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadPanier();
    }, []);

    const handleUpdateQuantity = async (tomeId: number, newQuantity: number) => {
        try {
            await updatePanierItem(tomeId, newQuantity);
            await loadPanier(); // Recharger le panier
        } catch (error) {
            console.error('Erreur lors de la mise à jour de la quantité:', error);
        }
    };

    const handleRemoveItem = async (tomeId: number) => {
        try {
            await removeFromPanier(tomeId);
            await loadPanier();
        } catch (error) {
            console.error('Erreur lors de la suppression:', error);
        }
    };

    const handleCommanderPanier = async () => {
        try {
            await commanderPanier();
            await loadPanier();
        } catch (error) {
            console.error('Erreur lors de la commande:', error);
        }
    };

    if (loading) {
        return (
            <div className="container mx-auto p-6">
                <div className="flex items-center justify-center h-64">
                    <div className="text-lg">Chargement du panier...</div>
                </div>
            </div>
        );
    }

    if (!panier || !panier.items || panier.items.length === 0) {
        return (
            <div className="container mx-auto p-6">
                <div className="flex flex-col items-center justify-center h-64 space-y-4">
                    <ShoppingCart className="h-16 w-16 text-muted-foreground" />
                    <h2 className="text-2xl font-bold">Votre panier est vide</h2>
                    <p className="text-muted-foreground">Ajoutez des tomes à votre panier pour commencer vos achats.</p>
                </div>
            </div>
        );
    }

    return (
        <div className="container mx-auto p-6 space-y-6">
            <div className="flex items-center justify-between">
                <h1 className="text-3xl font-bold">Mon Panier</h1>
                <div className="text-sm text-muted-foreground">
                    {panier.total_tomes} tome{panier.total_tomes > 1 ? 's' : ''} • {panier.total_prix}€
                </div>
            </div>

            <div className="grid gap-4">
                {panier.items.map((item: any) => (
                    <CartItem
                        key={item.id}
                        item={item}
                        onUpdateQuantity={handleUpdateQuantity}
                        onRemove={handleRemoveItem}
                    />
                ))}
            </div>

            <Card className="mt-6">
                <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                        <span>Résumé de la commande</span>
                        <span className="text-2xl font-bold">{panier.total_prix}€</span>
                    </CardTitle>
                </CardHeader>
                <CardContent>
                    <div className="space-y-2">
                        <div className="flex justify-between">
                            <span>Nombre de tomes:</span>
                            <span>{panier.total_tomes}</span>
                        </div>
                        <div className="flex justify-between font-bold text-lg">
                            <span>Total:</span>
                            <span>{panier.total_prix}€</span>
                        </div>
                    </div>
                    <Button className="w-full mt-4" size="lg" onClick={handleCommanderPanier}>
                        <CreditCard className="h-4 w-4 mr-2" />
                        Procéder au paiement
                    </Button>
                </CardContent>
            </Card>
        </div>
    );
}
