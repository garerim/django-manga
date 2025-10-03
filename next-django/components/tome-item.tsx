import { Avatar, AvatarImage, AvatarFallback } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { BookOpen, Plus } from "lucide-react";
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from "./ui/card";
import { Button } from "./ui/button";
import { addToPanier } from "@/utils/panier";

// Composant pour les cartes de tomes
export default function TomeItem({ tome }: { tome: any }) {
  return (
    <Card className="group hover:shadow-lg transition-all duration-300 hover:scale-[1.02] cursor-pointer">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-lg font-bold">
            Tome {tome.numero}
          </CardTitle>
          <Badge variant={tome.possesseurs_count > 0 ? "default" : "secondary"}>
            {tome.possesseurs_count} possesseur{tome.possesseurs_count > 1 ? 's' : ''}
          </Badge>
        </div>
      </CardHeader>

      <CardContent>
        <div className="flex items-center justify-center mb-4">
          {tome.image_url ? (
            <Avatar className="h-32 w-24 rounded-lg">
              <AvatarImage
                src={tome.image_url}
                alt={`Tome ${tome.numero}`}
                className="object-cover"
              />
              <AvatarFallback className="rounded-lg bg-gradient-to-br from-blue-500 to-purple-500 text-white font-bold text-lg">
                {tome.numero}
              </AvatarFallback>
            </Avatar>
          ) : (
            <div className="h-32 w-24 rounded-lg bg-muted flex items-center justify-center">
              <BookOpen className="h-8 w-8 text-muted-foreground" />
            </div>
          )}
        </div>
      </CardContent>
      <CardFooter>
        <Button onClick={() => addToPanier(tome.id)}>
          <Plus />
          Ajouter au panier
        </Button>
      </CardFooter>
    </Card>
  )
}