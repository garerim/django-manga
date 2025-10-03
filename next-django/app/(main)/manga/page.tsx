"use client"

import { useEffect, useState } from "react"
import { fetchMangas } from "@/utils/manga"
import MangaItem from "@/components/manga-item"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Search, RotateCcw } from "lucide-react"

export default function Manga() {
  const [produits, setProduits] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [minTomes, setMinTomes] = useState(0);

  const fetchProduits = async () => {
    try {
      const data = await fetchMangas(search, minTomes);
      setProduits(data.results);
    } catch (error) {
      console.error("Erreur lors du chargement des produits:", error);
      setProduits([]);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchProduits();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="text-muted-foreground">Chargement des mangas...</div>
      </div>
    )
  }

  return (
    <>
      {/* Section de recherche */}
      <Card className="mx-4 lg:mx-6">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Search className="h-5 w-5" />
            Recherche de mangas
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col sm:flex-row gap-4">
            <div className="flex-1">
              <Input
                type="text"
                placeholder="Rechercher un manga..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full"
              />
            </div>
            <div className="w-full sm:w-48">
              <Input
                type="text"
                placeholder="Tomes minimum"
                value={minTomes}
                onChange={(e) => setMinTomes(Number(e.target.value))}
                min={0}
                className="w-full"
              />
            </div>
            <div className="flex gap-2">
              <Button 
                onClick={() => fetchProduits()}
                className="flex items-center gap-2"
              >
                <Search className="h-4 w-4" />
                Rechercher
              </Button>
              <Button 
                variant="outline"
                onClick={() => {
                  setSearch("");
                  setMinTomes(0);
                  fetchProduits();
                }}
                className="flex items-center gap-2"
              >
                <RotateCcw className="h-4 w-4" />
                Réinitialiser
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Liste des mangas */}
      {Array.isArray(produits) && produits.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 px-4 lg:px-6">
          {produits.map((produit) => (
            <MangaItem key={produit.id} {...produit} />
          ))}
        </div>
      ) : (
        <div className="flex items-center justify-center p-8">
          <div className="text-muted-foreground">Aucun manga trouvé</div>
        </div>
      )}
    </>
  )
}
