# Códigos TCU-691

Esta es una compilación de los prototipos del TCU TC-691 reunidos en la carpeta de SharePoint «Prototipos TC-691 2025». Incluye sus códigos y documentos, junto con programas recuperados de GitHub y juegos de MakeCode Arcade incorporados posteriormente. Cada proyecto cuenta con una carpeta para su código y otra para su documentación.

## Programas y proyectos

### Prototipos 2025
- **WALL_E_TCU.ino.** Controla el movimiento de WALL-E mediante un acelerómetro y anima sus brazos y cabeza.
- **seguidor.ino.** Robot seguidor de línea con giros mediante distintas velocidades de las ruedas.
- **Seguidor_2.ino.** Robot seguidor de línea que gira deteniendo la rueda interior.
- **Codigo_Basurero_Inteligente.ino.** Abre la tapa y reproduce audio al detectar un objeto cercano.
- **Demo_LEDs.ino.** Apaga segmentos de dos tiras LED según la distancia detectada.
- **LEDs_juego_mate.ino.** Muestra bloques de colores que responden a la distancia y al tiempo sin detección.
- **LEDs_juego_saltos.ino.** Ilumina secciones aleatorias de 20 LED para una actividad de saltos.
- **LEDs_juego_saltos_variable.ino.** Variante de saltos con secciones de 30 LED y diferente separación y tiempo.
- **LEDs_juego_saltos_puntuacion.ino.** Detecta aciertos mediante distancia y muestra el resultado de una partida.
- **strike_a_pose_arduino.ino.** Controla el temporizador LED y envía la distancia a la laptop.
- **strike_a_pose.py.** Reconoce poses con la webcam y controla las rondas y la puntuación.
- **proyecto_juego_luces.ino.** Juego de pulsar cuando se enciende el LED central, con vidas, niveles y música.
- **simple.ino.** Activa pitidos y luces según la distancia y mantiene un servo oscilando.
- **arduino_STEM_demo.ino.** Lee distancia, temperatura, humedad, sonido y potenciómetro y envía los datos a la laptop.
- **gui_demo.py.** Muestra las lecturas de los sensores en un panel.
- **encendido_con_aplausos.ino.** Controla un relé mediante aplausos o comandos Bluetooth.
- **TC-691 Bot (código pendiente).** Carrito Raspberry Pi con control manual, trayectorias programadas, brazo y cámara.
- **Cámaras para carritos móviles (código pendiente).** Captura imágenes y video para explorar el entorno del carrito.
- **Regleta inteligente (código pendiente).** Permite encender y apagar una regleta mediante Bluetooth.
- **Piano casero (código pendiente, disponible en el PDF del libro).** Reproduce notas y melodías mediante botones, un zumbador y señales luminosas.
- **Carrito con control infrarrojo (código pendiente, disponible en el PDF del libro)** Controla el movimiento de un carrito mediante un control remoto infrarrojo.
- **Sistema de bola y viga (código pendiente)** Permite controlar la inclinación de una viga para mantener una bola en equilibrio.

### Makecode
- **Reparador de fugas (código disponible en .ts, NO se puede importar a Makecode, leer ReadMe de ese proyecto).** Recorre un mapa, suma puntos en casillas especiales y evita peligros.
- **Tetris de Reciclaje (código disponible en .ts, se puede importar a Makecode)** Lleva residuos al contenedor correspondiente para aumentar la salud ambiental.
- **Ocean Cleaner (código disponible en .ts, se puede importar a Makecode)** Recoge basura que llega por la derecha y evita enemigos.

## Estructura del directorio

```text
Codigos TCU-691/
├── README.md
├── Nombre_del_proyecto/
│   ├── docs/
│   │   ├── README.md
│   │   ├── Anexos de documentación
│   │   └── Documentos originales
│   └── codigo/
│       └── Programas y archivos de apoyo
└── Libro/
    └── docs/
        ├── README.md
        └── Libro_de_prototipos_electronicos_resultados.pdf
```

- **docs/README.md** presenta los materiales de cada proyecto y sus instrucciones disponibles.
- **docs/** reúne manuales, anexos y documentos originales. Los anexos complementan la información de las fuentes.
- **codigo/** contiene los programas. Algunos proyectos tienen carpetas separadas para sus variantes o aplicaciones de laptop. En los proyectos con código pendiente, esta carpeta queda preparada para incorporarlo.
- **Juegos_y_actividades_con_LED/** agrupa las cinco actividades de tiras LED, Strike a Pose y el juego de iluminación con música. Cada grupo conserva su documentación correspondiente.
- **Juegos_MakeCode_Arcade/** contiene los tres juegos recibidos como texto. Los recursos faltantes se indican en su README.
- **Robot_WALL_E/componentes_fisicos/** contiene los planos y modelos para construir el robot.
- **Libro/docs/** conserva el libro utilizado por varios proyectos. Su [README](Libro/docs/README.md) enlaza la documentación de los proyectos.

Para preparar una actividad, consulta primero el README dentro de docs/ del proyecto correspondiente. Allí se indican los archivos disponibles y los pendientes de recuperación o comprobación.
