import { Avatar, AvatarImage, AvatarFallback } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { BookOpen, Package, Calendar, Euro } from "lucide-react";
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from "./ui/card";
import { Button } from "./ui/button";

// Composant pour les items de commande
export default function OrderItem({ order }: { order: any }) {
  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'en_attente':
        return 'bg-yellow-100 text-yellow-800';
      case 'en_cours':
        return 'bg-blue-100 text-blue-800';
      case 'expedie':
        return 'bg-green-100 text-green-800';
      case 'livre':
        return 'bg-green-100 text-green-800';
      case 'annule':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusText = (status: string) => {
    switch (status.toLowerCase()) {
      case 'en_attente':
        return 'En attente';
      case 'en_cours':
        return 'En cours';
      case 'expedie':
        return 'Expédié';
      case 'livre':
        return 'Livré';
      case 'annule':
        return 'Annulé';
      default:
        return status;
    }
  };

  return (
    <Card className="group hover:shadow-lg transition-all duration-300">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-lg font-bold">
            Commande #{order.id}
          </CardTitle>
          <div className="flex items-center gap-2">
            <Badge className={getStatusColor(order.statut)}>
              {getStatusText(order.statut)}
            </Badge>
            <Badge variant="outline">
              {order.total_tomes} tome{order.total_tomes > 1 ? 's' : ''}
            </Badge>
          </div>
        </div>
      </CardHeader>

      <CardContent>
        <div className="space-y-4">
          {/* Informations de la commande */}
          <div className="flex items-center gap-4 text-sm text-muted-foreground">
            <div className="flex items-center gap-1">
              <Calendar className="h-4 w-4" />
              <span>Commande du {new Date(order.date_commande).toLocaleDateString('fr-FR')}</span>
            </div>
            <div className="flex items-center gap-1">
              <Euro className="h-4 w-4" />
              <span className="font-bold">{order.total_prix}€</span>
            </div>
          </div>

          {/* Liste des tomes */}
          <div className="space-y-2">
            <h4 className="font-medium text-sm text-muted-foreground">Tomes commandés:</h4>
            <div className="grid gap-2">
              {order.items?.map((item: any, index: number) => (
                <div key={index} className="flex items-center gap-3 p-2 bg-muted/50 rounded-lg">
                  <div className="flex-shrink-0">
                    {item.tome?.image_url ? (
                      <Avatar className="h-12 w-8 rounded">
                        <AvatarImage
                          src={item.tome.image_url}
                          alt={`Tome ${item.tome.numero}`}
                          className="object-cover"
                        />
                        <AvatarFallback className="rounded bg-gradient-to-br from-blue-500 to-purple-500 text-white text-xs">
                          {item.tome.numero}
                        </AvatarFallback>
                      </Avatar>
                    ) : (
                      <div className="h-12 w-8 rounded bg-muted flex items-center justify-center">
                        <BookOpen className="h-4 w-4 text-muted-foreground" />
                      </div>
                    )}
                  </div>
                  
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-sm truncate">
                      {item.tome?.manga_nom} - Tome {item.tome?.numero}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      Quantité: {item.quantite} • {item.prix_unitaire}€
                    </p>
                  </div>
                  
                  <div className="text-right">
                    <p className="font-medium text-sm">{item.prix_total}€</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </CardContent>

      <CardFooter className="pt-0">
        <div className="flex gap-2 w-full">
          <Button variant="outline" className="flex-1">
            <Package className="h-4 w-4 mr-2" />
            Détails
          </Button>
          {order.statut?.toLowerCase() === 'livre' && (
            <Button variant="outline" className="flex-1">
              Télécharger facture
            </Button>
          )}
        </div>
      </CardFooter>
    </Card>
  );
}
