import React from 'react'
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Avatar, AvatarFallback } from '@/components/ui/avatar'
import { Separator } from '@/components/ui/separator'
import { BookOpen, Eye } from 'lucide-react'
import { useRouter } from 'next/navigation'

interface MangaItemProps {
  id: number;
  nom: string;
  nombre_tome: number;
}

export default function MangaItem({ id, nom, nombre_tome }: MangaItemProps) {
  const router = useRouter();
  return (
    <Card className="group hover:shadow-lg transition-all duration-300 hover:scale-[1.02] cursor-pointer">
      <CardHeader className="pb-3">
        <div className="flex items-start gap-4">
          <Avatar className="h-20 w-16 rounded-lg">
            <AvatarFallback className="rounded-lg bg-gradient-to-br from-purple-500 to-pink-500 text-white font-bold text-lg">
              {nom.charAt(0).toUpperCase()}
            </AvatarFallback>
          </Avatar>
          
          <div className="flex-1 min-w-0">
            <CardTitle className="text-lg font-bold line-clamp-2 group-hover:text-primary transition-colors">
              {nom}
            </CardTitle>
            
            <div className="flex items-center gap-2 mt-2">
              <Badge variant="outline" className="text-xs">
                Manga
              </Badge>
            </div>
          </div>
        </div>
      </CardHeader>

      <CardContent className="pt-0">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4 text-sm text-muted-foreground">
            <div className="flex items-center gap-1">
              <BookOpen className="h-4 w-4" />
              <span>{nombre_tome} tomes</span>
            </div>
          </div>
        </div>
      </CardContent>

      <Separator />

      <CardFooter>
        <div className="flex w-full gap-2">
          <Button variant="outline" size="sm" className="flex-1" onClick={() => router.push(`/manga/${nom}`)}>
            <Eye className="h-4 w-4 mr-2" />
            Voir détails
          </Button>
        </div>
      </CardFooter>
    </Card>
  )
}
