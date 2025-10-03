'use client'

import TomeItem from '@/components/tome-item';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle } from '@/components/ui/card';
import { Pagination, PaginationContent, PaginationEllipsis, PaginationItem, PaginationLink, PaginationNext, PaginationPrevious } from '@/components/ui/pagination';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Separator } from '@/components/ui/separator';
import { fetchMangaDetail } from '@/utils/manga';
import { ArrowLeft, BookOpen, Euro, Users } from 'lucide-react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { useEffect, useState } from 'react';

export default function MangaDetailPage() {
    const { manga } = useParams();
    const [mangaData, setMangaData] = useState<any>(null);
    const [tomes, setTomes] = useState([])
    const [loading, setLoading] = useState(true);
    const [currentPage, setCurrentPage] = useState(1);
    const [tomesPerPage, setTomesPerPage] = useState(10);

    const loadMangaData = async (page: number = currentPage) => {
        try {
            setLoading(true);
            const data = await fetchMangaDetail(manga as string, page, tomesPerPage);
            setMangaData(data.manga);
            setTomes(data.tomes);
            setCurrentPage(page);
        } catch (error) {
            console.error("Erreur lors du chargement des données:", error);
        } finally {
            setLoading(false);
        }
    };

    const handleTomesPerPageChange = async (value: string) => {
        const newTomesPerPage = parseInt(value);
        setTomesPerPage(newTomesPerPage);
        // Utiliser la nouvelle valeur directement au lieu de la valeur du state
        try {
            setLoading(true);
            const data = await fetchMangaDetail(manga as string, currentPage, newTomesPerPage);
            setMangaData(data.manga);
            setTomes(data.tomes);
        } catch (error) {
            console.error("Erreur lors du chargement des données:", error);
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        loadMangaData(1);
    }, [manga]);

    if (loading) {
        return (
            <div className="flex items-center justify-center p-8">
                <div className="text-muted-foreground">Chargement des détails du manga...</div>
            </div>
        )
    }

    if (!mangaData) {
        return (
            <div className="flex items-center justify-center p-8">
                <div className="text-muted-foreground">Manga non trouvé</div>
            </div>
        )
    }

    return (
        <div className="space-y-6">
            {/* Bouton retour */}
            <div className="flex items-center gap-4">
                <Link href="/manga">
                    <Button variant="outline" size="sm" className="flex items-center gap-2">
                        <ArrowLeft className="h-4 w-4" />
                        Retour
                    </Button>
                </Link>
            </div>

            {/* Informations principales du manga */}
            <Card className="mx-4 lg:mx-6">
                <CardHeader>
                    <div className="flex items-start gap-6">
                        <Avatar className="h-24 w-20 rounded-lg">
                            <AvatarFallback className="rounded-lg bg-gradient-to-br from-orange-500 to-red-500 text-white font-bold text-2xl">
                                {mangaData.nom.charAt(0).toUpperCase()}
                            </AvatarFallback>
                        </Avatar>

                        <div className="flex-1">
                            <CardTitle className="text-3xl font-bold mb-2">
                                {mangaData.nom}
                            </CardTitle>

                            <div className="flex items-center gap-4 text-muted-foreground mb-4">
                                <div className="flex items-center gap-1">
                                    <BookOpen className="h-4 w-4" />
                                    <span>{mangaData.nombre_tome} tomes</span>
                                </div>
                                <div className="flex items-center gap-1">
                                    <Euro className="h-4 w-4" />
                                    <span>{mangaData.prix}€</span>
                                </div>
                            </div>

                            <div className="flex items-center gap-2">
                                <Badge variant="outline" className="text-sm">
                                    Manga
                                </Badge>
                                <Badge variant="secondary" className="text-sm">
                                    ID: {mangaData.id}
                                </Badge>
                            </div>
                        </div>
                    </div>
                </CardHeader>
            </Card>

            <Separator />

            {/* Liste des tomes */}
            <div className="px-4 lg:px-6">
                <div className="flex items-center justify-between mb-6">
                    <h2 className="text-2xl font-bold">Collection des tomes</h2>
                    <div className="flex items-center gap-2 text-sm text-muted-foreground">
                        <Users className="h-4 w-4" />
                        <span>{tomes.length} tomes au total</span>
                    </div>
                </div>

                {tomes.length > 0 ? (
                    <>
                        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
                            {tomes.map((tome: any) => (
                                <TomeItem key={tome.id} tome={tome} />
                            ))}
                        </div>

                        {/* Pagination */}
                        <div className="flex items-center justify-center mt-8">
                            <Pagination>
                                <PaginationContent>
                                    <PaginationItem>
                                        <PaginationPrevious
                                            onClick={() => loadMangaData(currentPage - 1)}
                                            className={currentPage === 1 ? "pointer-events-none opacity-50" : "cursor-pointer"}
                                        />
                                    </PaginationItem>

                                    {Array.from({ length: Math.ceil(mangaData.nombre_tome / tomesPerPage) }).map((_, index) => (
                                        <PaginationItem key={index}>
                                            <PaginationLink
                                                onClick={() => loadMangaData(index + 1)}
                                                isActive={index + 1 === currentPage}
                                                className="cursor-pointer"
                                            >
                                                {index + 1}
                                            </PaginationLink>
                                        </PaginationItem>
                                    ))}

                                    <PaginationItem>
                                        <PaginationNext
                                            onClick={() => loadMangaData(currentPage + 1)}
                                            className="cursor-pointer"
                                        />
                                    </PaginationItem>
                                </PaginationContent>
                            </Pagination>

                            <div className="flex items-center gap-2">
                                <span>Tomes par page</span>
                            </div>
                            <Select
                                onValueChange={(value) => handleTomesPerPageChange(value)}
                                value={`${tomesPerPage}`}
                                defaultValue='10'
                            >
                                <SelectTrigger>
                                    <SelectValue placeholder="Nombre de tomes par page" />
                                </SelectTrigger>
                                <SelectContent>
                                    <SelectItem value="10">10</SelectItem>
                                    <SelectItem value="20">20</SelectItem>
                                    <SelectItem value="30">30</SelectItem>
                                    <SelectItem value="40">40</SelectItem>
                                    <SelectItem value="50">50</SelectItem>
                                </SelectContent>
                            </Select>
                        </div>
                    </>
                ) : (
                    <div className="flex items-center justify-center p-8">
                        <div className="text-muted-foreground">Aucun tome disponible</div>
                    </div>
                )}
            </div>
        </div>
    )
}
