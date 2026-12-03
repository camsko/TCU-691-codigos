namespace SpriteKind {
    export const Contenedor = SpriteKind.create()
    export const cuadrotexto = SpriteKind.create()
}
function CrearEcosistema () {
    Arbol = sprites.create(assets.image`forestTree1`, SpriteKind.Player)
    Arbol.setPosition(149, 79)
    flor = sprites.create(assets.image`decoration10`, SpriteKind.Player)
    flor.setPosition(19, 82)
    nube = sprites.create(assets.image`cloud`, SpriteKind.Player)
    nube.setPosition(15, 24)
}
function Inicializacion () {
    TipoContenedor = "organico"
    ContenedorCorrecto = sprites.create(img`
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        `, SpriteKind.Contenedor)
    ResiduoActual = sprites.create(img`
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        `, SpriteKind.Player)
    SaludAmbiental = 50
    cuadrotexto = sprites.create(img`
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        `, SpriteKind.cuadrotexto)
    cuadrotexto.setPosition(80, 30)
}
function CrearResiduo () {
    pause(2000)
    if (randint(0, 1) == 0) {
        TipoResiduo = "organico"
        ResiduoActual = sprites.create(assets.image`Banano`, SpriteKind.Player)
        ContenedorCorrecto = ContenedorOrganico
    } else {
        TipoResiduo = "inorganico"
        ResiduoActual = sprites.create(assets.image`computer1`, SpriteKind.Player)
        ContenedorCorrecto = contenedorinorganico
    }
    ResiduoActual.setPosition(80, 0)
}
function CrearContenedores () {
    ContenedorOrganico = sprites.create(assets.image`Basurero1`, SpriteKind.Contenedor)
    ContenedorOrganico.setPosition(40, 100)
    contenedorinorganico = sprites.create(assets.image`Basurero0`, SpriteKind.Contenedor)
    contenedorinorganico.setPosition(120, 100)
}
sprites.onOverlap(SpriteKind.Player, SpriteKind.Contenedor, function (sprite, otherSprite) {
    if (ResiduoActual.overlapsWith(ContenedorCorrecto)) {
        SaludAmbiental += 10
        effects.confetti.startScreenEffect(500)
        cuadrotexto.sayText("salud ambiental: " + SaludAmbiental + "%", 2000, false)
        pause(200)
    } else {
        SaludAmbiental += -10
        cuadrotexto.sayText("salud ambiental: " + SaludAmbiental + "%", 2000, false)
        pause(200)
    }
    sprites.destroy(ResiduoActual)
    pause(100)
    CrearResiduo()
    calcularcontaminacion()
})
controller.right.onEvent(ControllerButtonEvent.Pressed, function () {
    ResiduoActual.x += 10
})
controller.left.onEvent(ControllerButtonEvent.Pressed, function () {
    ResiduoActual.x += -10
})
function HacerEcosistemaLimpio () {
    Arbol.setImage(assets.image`forestTree1`)
    flor.setImage(assets.image`decoration10`)
    nube.setImage(assets.image`cloud`)
}
function calcularcontaminacion () {
    if (SaludAmbiental <= 40) {
        HacerEcosistemaLimpio()
    } else {
        HacerEcosistemaContaminado()
    }
    if (SaludAmbiental >= 100) {
        game.gameOver(true)
    }
    if (SaludAmbiental <= 0) {
        game.gameOver(false)
    }
}
function HacerEcosistemaContaminado () {
    Arbol.setImage(assets.image`forestTree3`)
    flor.setImage(assets.image`decoration11`)
    nube.setImage(assets.image`cloud0`)
}
let PosicionResiduo = 0
let contenedorinorganico: Sprite = null
let ContenedorOrganico: Sprite = null
let TipoResiduo = ""
let cuadrotexto: Sprite = null
let SaludAmbiental = 0
let ResiduoActual: Sprite = null
let ContenedorCorrecto: Sprite = null
let TipoContenedor = ""
let nube: Sprite = null
let flor: Sprite = null
let Arbol: Sprite = null
scene.setBackgroundImage(assets.image`cityscape`)
Inicializacion()
CrearContenedores()
CrearResiduo()
CrearEcosistema()
forever(function () {
    if (ResiduoActual && ResiduoActual.y >= 110) {
        SaludAmbiental += -10
        sprites.destroy(ResiduoActual)
        pause(200)
        cuadrotexto.sayText("salud ambiental: " + SaludAmbiental + "%", 2000, false)
        CrearResiduo()
        calcularcontaminacion()
    }
})
forever(function () {
    if (ResiduoActual != sprites.create(img`
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        . . . . . . . . . . . . . . . . 
        `, SpriteKind.Player)) {
        ResiduoActual.y += 2
        PosicionResiduo = 0
        pause(100)
    }
})
