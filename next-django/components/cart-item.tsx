import { Avatar, AvatarImage, AvatarFallback } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { BookOpen, Minus, Plus, Trash2 } from "lucide-react";
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from "./ui/card";
import { Button } from "./ui/button";
import { Input } from "./ui/input";

// Composant pour les items du panier
export default function CartItem({ item, onUpdateQuantity, onRemove }: { 
  item: any, 
  onUpdateQuantity: (tomeId: number, newQuantity: number) => void,
  onRemove: (tomeId: number) => void 
}) {
  const handleQuantityChange = (newQuantity: number) => {
    if (newQuantity > 0) {
      onUpdateQuantity(item.tome.id, newQuantity);
    }
  };

  return (
    <Card className="group hover:shadow-lg transition-all duration-300">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-lg font-bold">
            {item.tome.manga_nom} - Tome {item.tome.numero}
          </CardTitle>
          <Badge variant="default">
            {item.prix_unitaire}€
          </Badge>
        </div>
      </CardHeader>

      <CardContent>
        <div className="flex items-center gap-4">
          <div className="flex-shrink-0">
            {item.tome.image_url ? (
              <Avatar className="h-24 w-16 rounded-lg">
                <AvatarImage
                  src={item.tome.image_url}
                  alt={`Tome ${item.tome.numero}`}
                  className="object-cover"
                />
                <AvatarFallback className="rounded-lg bg-gradient-to-br from-blue-500 to-purple-500 text-white font-bold">
                  {item.tome.numero}
                </AvatarFallback>
              </Avatar>
            ) : (
              <div className="h-24 w-16 rounded-lg bg-muted flex items-center justify-center">
                <BookOpen className="h-6 w-6 text-muted-foreground" />
              </div>
            )}
          </div>
          
          <div className="flex-1">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-muted-foreground">Quantité:</span>
              <div className="flex items-center gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => handleQuantityChange(item.quantite - 1)}
                  disabled={item.quantite <= 1}
                >
                  <Minus className="h-4 w-4" />
                </Button>
                <Input
                  type="number"
                  value={item.quantite}
                  onChange={(e) => handleQuantityChange(parseInt(e.target.value) || 1)}
                  className="w-16 text-center"
                  min="1"
                />
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => handleQuantityChange(item.quantite + 1)}
                >
                  <Plus className="h-4 w-4" />
                </Button>
              </div>
            </div>
            
            <div className="flex justify-between items-center">
              <span className="text-sm text-muted-foreground">
                Prix unitaire: {item.prix_unitaire}€
              </span>
              <span className="font-bold text-lg">
                Total: {item.prix_total}€
              </span>
            </div>
          </div>
        </div>
      </CardContent>

      <CardFooter className="pt-0">
        <Button 
          variant="destructive" 
          onClick={() => onRemove(item.tome.id)}
          className="w-full"
        >
          <Trash2 className="h-4 w-4 mr-2" />
          Supprimer du panier
        </Button>
      </CardFooter>
    </Card>
  );
}
