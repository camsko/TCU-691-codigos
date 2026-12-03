# Juegos de MakeCode Arcade

Tres programas recibidos como texto, guardados en codigo/. Los nombres siguientes son descriptivos y se asignaron para organizarlos. Los títulos originales y la autoría quedan por confirmar.

| Archivo | Función corta |
| --- | --- |
| Reparador de Fugas: [Reparador_de_fugas/main.ts](../codigo/Reparador_de_fugas/main.ts) | Recorrer un mapa, sumar puntos en casillas especiales y evitar peligros. |
| Tetris de Reciclaje: [Clasificacion_de_residuos/main.ts](../codigo/Clasificacion_de_residuos/main.ts) | Llevar residuos al contenedor correspondiente para aumentar la salud ambiental. |
| Ocean Cleaner: [Recoleccion_de_objetos/main.ts](../codigo/Recoleccion_de_objetos/main.ts) | Recoger objetos que llegan por la derecha y evitar enemigos. |

## Cómo abrirlos en Makecode para preparar el 

1. Abre [MakeCode Arcade](https://arcade.makecode.com/) y crea un proyecto por juego.
2. En la vista JavaScript, pega el contenido del main.ts correspondiente.
4. Usa el simulador para comprobar movimiento, puntuación y final de partida.

Para recuperar el Reparador de Fugas debes seguir las instrucciones de abajo.

## Reparador de fugas

- **Control.** Flechas para mover el personaje en cuatro direcciones.
- **Reglas.** Empieza con tres vidas, cero puntos y un contador de 60 segundos. Pisar myTile suma un punto y elimina esa casilla. Pisar lava resta una vida. Llegar a hazardWater activa la victoria; no exige un puntaje mínimo.
- **Obstáculos.** Cada cinco segundos aparece un enemigo que rebota. La destrucción de un enemigo resta una vida.
- **Como importar este juego** Este juego NO se puede importar directamente desde .ts en Makecode. Debes primero importar las extensiones `animation` y `arcade-tile-util` en Makecode. Luego, debes utilizar este Link para copiar los bloques: [Link del proyecto](https://makecode.com/_X1PC45atkToT)


## Tetris de Reciclaje

- **Control.** Izquierda y derecha desplazan el residuo 10 píxeles por pulsación. El residuo baja automáticamente.
- **Reglas.** La salud ambiental comienza en 50. Clasificar correctamente suma 10; usar otro contenedor o dejar caer el residuo hasta y >= 110 resta 10. Se gana al llegar a 100 y se pierde al llegar a 0. El código distingue «orgánico» e «inorgánico» y usa un banano y una computadora como ejemplos.
- **Recursos faltantes.** forestTree1, forestTree3, decoration10, decoration11, cloud, cloud0, Banano, computer1, Basurero1, Basurero0 y cityscape.


## Ocean Cleaner

- **Control.** Flechas para mover al personaje dentro de la pantalla.
- **Reglas.** Empieza con tres vidas y cero puntos. Cada 700 ms aparece un objeto que avanza hacia la izquierda. Recoger un sprite de tipo Basura suma 10 puntos; tocar un enemigo resta una vida. Con cero vidas termina la partida. El archivo no define una condición de victoria.
- **Recursos.** El fondo, el personaje y los objetos están dibujados dentro del código. Usa animaciones. 


