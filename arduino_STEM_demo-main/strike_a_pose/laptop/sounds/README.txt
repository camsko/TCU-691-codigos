Sonidos para Strike a Pose
==========================

El juego carga audio desde esta carpeta. Para cada nombre lógico a continuación, busca
<nombre>.ogg, luego <nombre>.wav, luego <nombre>.mp3 -- el primero encontrado gana. Para usar
tu propia pista, simplemente coloca un archivo aquí con el nombre correspondiente (cualquiera de esas
extensiones) y anula el marcador de posición generado. No se necesitan cambios de código.

Nombres lógicos:
  music_menu   música en bucle en la pantalla de espera / resultados
  music_game   música en bucle mientras un niño está jugando
  sfx_start    señal cuando un niño comienza (ESPACIO)
  sfx_round    señal corta al inicio de cada ronda
  sfx_hit      pose coincidió a tiempo (éxito)
  sfx_miss     se acabó el temporizador (fallo)
  sfx_finish   el niño terminó todas las rondas (fanfarria)

Si falta un marcador de posición, el juego sintetiza un .wav chiptune simple en el
primer arranque. Para (re)generar todos los marcadores de posición:

    python make_sounds.py

Consejo: los archivos de música deben repetirse sin interrupciones. Ajustar los volúmenes
(MUSIC_VOLUME, SFX_VOLUME, DUCK_VOLUME) al inicio de audio.py. Presionar 'm' en el
juego para silenciar/activar.

Nota: los archivos de audio reales (.wav/.ogg/.mp3) están en .gitignore para mantener el
repositorio liviano -- solo este README está rastreado. Generar o colocar los archivos localmente.
