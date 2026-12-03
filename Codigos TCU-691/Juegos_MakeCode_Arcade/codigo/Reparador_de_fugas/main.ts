enum ActionKind {
    Walking,
    Idle,
    Jumping,
    WalkingDerecha,
    WalkingIzquierda,
    WalkingUp,
    WalkingDown
}
function crearMuros () {
    tileUtil.setWalls(sprites.vehicle.roadVertical, true)
    tileUtil.setWalls(sprites.vehicle.roadHorizontal, true)
    tileUtil.setWalls(sprites.vehicle.roadIntersection4, true)
    tileUtil.setWalls(sprites.vehicle.roadTurn2, true)
    tileUtil.setWalls(sprites.vehicle.roadTurn4, true)
    tileUtil.setWalls(sprites.vehicle.roadTurn3, true)
    tileUtil.setWalls(sprites.vehicle.roadTurn1, true)
}
scene.onOverlapTile(SpriteKind.Player, assets.tile`myTile`, function (sprite, location) {
    tiles.setTileAt(location, assets.tile`transparency16`)
    info.changeScoreBy(1)
})
controller.down.onEvent(ControllerButtonEvent.Pressed, function () {
    animation.setAction(Reparador, ActionKind.WalkingDown)
})
scene.onOverlapTile(SpriteKind.Player, sprites.dungeon.hazardLava0, function (sprite, location) {
    tiles.setTileAt(location, assets.tile`transparency16`)
    info.changeLifeBy(-1)
})
controller.anyButton.onEvent(ControllerButtonEvent.Released, function () {
    animation.setAction(Reparador, ActionKind.Idle)
})
controller.right.onEvent(ControllerButtonEvent.Pressed, function () {
    animation.setAction(Reparador, ActionKind.WalkingDerecha)
})
controller.left.onEvent(ControllerButtonEvent.Pressed, function () {
    animation.setAction(Reparador, ActionKind.WalkingIzquierda)
})
function inicio () {
    effects.blizzard.startScreenEffect(100)
    game.showLongText("¡Ohh no! Hay demasiadas fugas.", DialogLayout.Bottom)
}
scene.onOverlapTile(SpriteKind.Player, sprites.dungeon.hazardWater, function (sprite, location) {
    game.gameOver(true)
    game.setGameOverEffect(true, effects.slash)
    game.setGameOverPlayable(true, music.melodyPlayable(music.magicWand), false)
})
controller.up.onEvent(ControllerButtonEvent.Pressed, function () {
    animation.setAction(Reparador, ActionKind.WalkingUp)
})
info.onLifeZero(function () {
    game.gameOver(false)
    game.setGameOverMessage(false, "GAME OVER!")
    game.setGameOverPlayable(false, music.melodyPlayable(music.wawawawaa), false)
})
function crearJugador (jugador: Sprite) {
    controller.moveSprite(jugador)
    tiles.placeOnRandomTile(jugador, sprites.dungeon.collectibleInsignia)
    scene.cameraFollowSprite(jugador)
    info.setScore(0)
    info.setLife(3)
}
function caminar () {
    caminarDerecha = animation.createAnimation(ActionKind.WalkingDerecha, 50)
    animation.attachAnimation(Reparador, caminarDerecha)
    caminarDerecha.addAnimationFrame(img`
        . . . . . . f f f f 4 4 f . . . 
        . . . . f f 2 f 5 4 5 5 4 f . . 
        . . . f 2 2 2 2 4 5 5 5 5 f . . 
        . . f 2 2 2 2 2 2 4 4 4 2 f . . 
        . . f 2 2 2 2 2 2 2 2 2 2 f . . 
        . . f 2 2 2 2 2 2 2 2 2 2 2 f . 
        . . f 2 2 2 2 f f 2 2 2 2 2 f . 
        . . f 2 2 2 2 f b f 2 2 2 2 f . 
        . . f 2 2 2 2 e 1 f 4 4 2 f . . 
        . f f 2 2 2 2 f 4 4 4 4 f . . . 
        . f 2 2 2 2 f f f e e e f . . . 
        . . f 2 2 f 4 4 e d d d f . . . 
        . . . f f e 4 4 e d d d f . . . 
        . . . . f b e e b d b d b f . . 
        . . . . f f d 1 d 1 d 1 f f . . 
        . . . . . . f f b b f f . . . . 
        `)
    caminarDerecha.addAnimationFrame(img`
        . . . . . . . . . . . . . . . . 
        . . . . . . f f f f 4 4 f . . . 
        . . . . f f 2 f 5 4 5 5 4 f . . 
        . . . f 2 2 2 2 4 5 5 5 5 f . . 
        . . f 2 2 2 2 2 2 4 4 4 2 f . . 
        . . f 2 2 2 2 2 2 2 2 2 2 2 f . 
        . . f 2 2 2 2 2 2 2 2 2 2 2 f . 
        . . f 2 2 2 2 f f 2 2 2 2 2 f . 
        . f f 2 2 2 2 f b f 2 2 2 f . . 
        . f 2 2 2 2 2 e 1 f 4 4 2 . . . 
        . f 2 2 2 2 2 f 4 4 4 4 f . . . 
        . . f 2 2 2 4 4 e d d d f . . . 
        . . . f f f 4 4 e d d d f . . . 
        . . . f b b e e b b d d d f . . 
        . . . . f b d d 1 d 1 d b f . . 
        . . . . . f f f b b f f f . . . 
        `)
    caminarIzquierda = animation.createAnimation(ActionKind.WalkingIzquierda, 50)
    animation.attachAnimation(Reparador, caminarIzquierda)
    caminarIzquierda.addAnimationFrame(img`
        . . . f 4 4 f f f f . . . . . . 
        . . f 4 5 5 4 5 f b f f . . . . 
        . . f 5 5 5 5 4 e 2 2 b f . . . 
        . . f e 4 4 4 e 2 2 2 2 b f . . 
        . . f 2 2 2 2 2 2 2 2 2 2 f . . 
        . f 2 2 2 2 2 2 2 2 2 2 2 f . . 
        . f 2 2 2 2 2 f f 2 2 2 2 f . . 
        . f 2 2 2 2 f b f 2 2 2 2 f . . 
        . . f 2 4 4 f 1 e 2 2 2 2 f . . 
        . . . f 4 4 4 4 f 2 2 2 2 f f . 
        . . . f e e e f f f 2 2 2 2 f . 
        . . . f d d d e 4 4 f 2 2 f . . 
        . . . f d d d e 4 4 e f f . . . 
        . . f b d b d b e e b f . . . . 
        . . f f 1 d 1 d 1 d f f . . . . 
        . . . . f f b b f f . . . . . . 
        `)
    caminarIzquierda.addAnimationFrame(img`
        . . . . . . . . . . . . . . . . 
        . . . f 4 4 f f f f . . . . . . 
        . . f 4 5 5 4 5 f 2 f f . . . . 
        . . f 5 5 5 5 4 e 2 2 2 f . . . 
        . . f e 4 4 4 e 2 2 2 2 2 f . . 
        . f 2 2 2 2 2 2 2 2 2 2 2 f . . 
        . f 2 2 2 2 2 2 2 2 2 2 2 f . . 
        . f 2 2 2 2 2 f f 2 2 2 2 f . . 
        . . f 2 2 2 f b f 2 2 2 2 f f . 
        . . . 2 4 4 f 1 e 2 2 2 2 2 f . 
        . . . f 4 4 4 4 f 2 2 2 2 2 f . 
        . . . f d d d e 4 4 2 2 2 f . . 
        . . . f d d d e 4 4 f f f . . . 
        . . f d d d b b e e b b f . . . 
        . . f b d 1 d 1 d d b f . . . . 
        . . . f f f b b f f f . . . . . 
        `)
    caminarArriba = animation.createAnimation(ActionKind.WalkingUp, 50)
    animation.attachAnimation(Reparador, caminarArriba)
    caminarArriba.addAnimationFrame(img`
        . . . . . . . . . . . . . . . . 
        . . . . . f f 4 4 f f . . . . . 
        . . . . f 5 4 5 5 4 5 f . . . . 
        . . . f e 2 2 2 2 2 2 e f . . . 
        . . f 2 2 2 2 2 2 2 2 2 2 f . . 
        . . f 2 2 2 2 2 2 2 2 2 2 f . . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        f 2 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        f 2 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        f f 2 2 2 2 2 2 2 2 2 2 2 f . . 
        . f 2 2 2 f f 2 2 f f f 2 c . . 
        . . . f b b d b d d e 4 4 e . . 
        . . . f f 1 1 d 1 d e e f . . . 
        . . . . . f b b f f f . . . . . 
        `)
    caminarArriba.addAnimationFrame(img`
        . . . . . f f 4 4 f f . . . . . 
        . . . . f 5 4 5 5 4 5 f . . . . 
        . . . f e 2 2 2 2 2 2 e f . . . 
        . . f 2 2 2 2 2 2 2 2 2 2 f . . 
        . . f 2 2 2 2 2 2 2 2 2 2 f . . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        f 2 2 2 2 2 2 2 2 2 2 2 2 2 c f 
        f 2 2 2 2 2 2 2 2 2 2 2 2 2 b f 
        . f 2 2 2 2 2 2 2 2 2 2 c c f . 
        . . e 4 2 f f f f f f c 4 e . . 
        . . e f b d b d b d b b f e . . 
        . . . f f 1 d 1 d 1 d f f . . . 
        . . . . . f f b b f f . . . . . 
        `)
    caminarArriba.addAnimationFrame(img`
        . . . . . . . . . . . . . . . . 
        . . . . . f f 4 4 f f . . . . . 
        . . . . f 5 4 5 5 4 5 f . . . . 
        . . . f e 2 2 2 2 2 2 e f . . . 
        . . f 2 2 2 2 2 2 2 2 2 b f . . 
        . . f 2 2 2 2 2 2 2 2 2 2 f . . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 c f 
        . f c 2 2 2 2 2 2 2 2 2 2 2 2 f 
        . . f c 2 2 2 2 2 2 2 2 2 2 f f 
        . . c e f f f f f f f c c c f . 
        . . e 4 4 e d d b d b b f . . . 
        . . . f e e d 1 d 1 1 f f . . . 
        . . . . . f f f b b f . . . . . 
        `)
    caminarAbajo = animation.createAnimation(ActionKind.WalkingDown, 50)
    animation.attachAnimation(Reparador, caminarAbajo)
    caminarAbajo.addAnimationFrame(img`
        . . . . . . . f f . . . . . . . 
        . . . . . f f 4 4 f f . . . . . 
        . . . . f 5 4 5 5 4 5 f . . . . 
        . . . f e 4 5 5 5 5 4 e f . . . 
        . . f 2 2 e 4 4 4 4 e 2 2 f . . 
        . f e 2 2 2 2 2 2 2 2 2 2 e f . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 f f 2 2 2 2 f f 2 2 f . 
        f f 2 2 f b f 2 2 f b f 2 2 f f 
        f 2 2 2 e 1 f 4 4 f 1 e 2 2 2 f 
        . f 2 2 e e 4 4 4 4 4 f 2 2 f . 
        . . f 4 4 4 e d d d b f e f . . 
        . . f e 4 4 e d d d d c 4 e . . 
        . . . f e e d d b d b b f e . . 
        . . . f f 1 d 1 d 1 1 f f . . . 
        . . . . . f f f b b f . . . . . 
        `)
    caminarAbajo.addAnimationFrame(img`
        . . . . . f f 4 4 f f . . . . . 
        . . . . f 5 4 5 5 4 5 f . . . . 
        . . . f e 4 5 5 5 5 4 e f . . . 
        . . f 2 2 e 4 4 4 4 e 2 2 f . . 
        . . f 2 2 2 2 2 2 2 2 2 2 f . . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 f f 2 2 2 2 f f 2 2 f . 
        . f 2 2 f b f 2 2 f b f 2 2 f . 
        . f 2 2 e 1 f 4 4 f 1 e 2 2 f . 
        f f 2 2 f 4 4 4 4 4 4 f 2 2 f f 
        f 2 2 f f f e e e e f f f 2 2 f 
        . f 2 2 f b d d d d b f 2 2 f . 
        . . 2 4 c d d d d d d c 4 2 . . 
        . . 2 f b d b d b d b b f 2 . . 
        . . . f f 1 d 1 d 1 d f f . . . 
        . . . . . f f b b f f . . . . . 
        `)
    caminarAbajo.addAnimationFrame(img`
        . . . . . . . f f . . . . . . . 
        . . . . . f f 4 4 f f . . . . . 
        . . . . f 5 4 5 5 4 5 f . . . . 
        . . . f e 4 5 5 5 5 4 e f . . . 
        . . f 2 2 e 4 4 4 4 e 2 2 f . . 
        . f e 2 2 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 e 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 f f 2 2 2 2 f f 2 2 f . 
        f f 2 2 f b f 2 2 f b f 2 2 f f 
        f 2 2 2 e 1 f 4 4 f 1 e 2 2 2 f 
        . f 2 2 f 4 4 4 4 4 e e 2 2 f . 
        . . f 2 f b d d d e 4 4 4 f . . 
        . . e 4 c d d d d e 4 4 e f . . 
        . . e f b b d b d d e e f . . . 
        . . . f f 1 1 d 1 d 1 f f . . . 
        . . . . . f b b f f f . . . . . 
        `)
    reposo = animation.createAnimation(ActionKind.Idle, 10)
    animation.attachAnimation(Reparador, reposo)
    reposo.addAnimationFrame(img`
        . . . . . f f 4 4 f f . . . . . 
        . . . . f 5 4 5 5 4 5 f . . . . 
        . . . f 2 4 5 5 5 5 4 2 f . . . 
        . . f 2 2 2 4 4 4 4 2 2 b f . . 
        . . f 2 2 2 2 2 2 2 2 2 2 f . . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 2 2 2 2 2 2 2 2 2 2 f . 
        . f 2 2 2 b f 4 4 f b 2 2 2 f . 
        . f 2 2 2 1 f 4 4 f 1 2 2 2 f . 
        f f 2 2 2 4 4 4 4 4 4 2 2 2 f f 
        f 2 2 2 2 f e e e e f 2 2 2 2 f 
        . f e e 2 b d d d d b 2 e e f . 
        . . e 4 c d d d d d d c 4 e . . 
        . . e f b d b d b d b b f e . . 
        . . . f f 1 d 1 d 1 d f f . . . 
        . . . . . f f b b f f . . . . . 
        `)
}
sprites.onDestroyed(SpriteKind.Enemy, function (sprite) {
    info.setLife(info.life() - 1)
})
sprites.onOverlap(SpriteKind.Player, SpriteKind.Enemy, function (sprite, otherSprite) {
    sprites.destroy(Basura, effects.ashes, 100)
})
let Basura: Sprite = null
let reposo: animation.Animation = null
let caminarAbajo: animation.Animation = null
let caminarArriba: animation.Animation = null
let caminarIzquierda: animation.Animation = null
let caminarDerecha: animation.Animation = null
let Reparador: Sprite = null
scene.setBackgroundColor(7)
tiles.setCurrentTilemap(tilemap`level1`)
Reparador = sprites.create(img`
    . . . . . . . . . . b 5 b . . . 
    . . . . . . . . . b 5 b . . . . 
    . . . . . . b b b b b b . . . . 
    . . . . . b b 5 5 5 5 5 b . . . 
    . . . . b b 5 d 1 f 5 d 4 c . . 
    . . . . b 5 5 1 f f d d 4 4 4 b 
    . . . . b 5 5 d f b 4 4 4 4 b . 
    . . . b d 5 5 5 5 4 4 4 4 b . . 
    . . b d d 5 5 5 5 5 5 5 5 b . . 
    . b d d d d 5 5 5 5 5 5 5 5 b . 
    b d d d b b b 5 5 5 5 5 5 5 b . 
    c d d b 5 5 d c 5 5 5 5 5 5 b . 
    c b b d 5 d c d 5 5 5 5 5 5 b . 
    . b 5 5 b c d d 5 5 5 5 5 d b . 
    b b c c c d d d d 5 5 5 b b . . 
    . . . c c c c c c c c b b . . . 
    `, SpriteKind.Player)
inicio()
crearJugador(Reparador)
caminar()
crearMuros()
info.startCountdown(60)
music.play(music.stringPlayable("C5 G B A F A C5 B ", 120), music.PlaybackMode.LoopingInBackground)
game.onUpdateInterval(5000, function () {
    Basura = sprites.create(assets.image`myImage0`, SpriteKind.Enemy)
    Basura.setPosition(randint(70, 157), randint(0, 200))
    Basura.setVelocity(100, 100)
    Basura.setBounceOnWall(true)
})
