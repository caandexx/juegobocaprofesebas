import pygame
import sys
import random
import math
from pygame import gfxdraw

# Inicializar pygame
pygame.init()

# Configuración de la pantalla
WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Boca Juniors - Juego de Probabilidades Históricas")

# Colores
AZUL = (0, 56, 147)
AMARILLO = (255, 205, 0)
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
GRIS = (200, 200, 200)
GRIS_OSCURO = (100, 100, 100)
ROJO = (220, 0, 0)
VERDE = (0, 180, 0)
VERDE_CESPED = (0, 150, 0)

# Fuentes
font_large = pygame.font.SysFont("Arial", 36, bold=True)
font_medium = pygame.font.SysFont("Arial", 24)
font_small = pygame.font.SysFont("Arial", 18)

# Clase para el jugador que patea penales
class Jugador:
    def __init__(self):
        self.x = 200
        self.y = HEIGHT - 150
        self.width = 40
        self.height = 80
        self.animacion_patear = False
        self.frame_animacion = 0
        self.pelota_x = self.x + 50
        self.pelota_y = self.y + 20
        self.pelota_vel_x = 0
        self.pelota_vel_y = 0
        self.pelota_activa = False
        self.direccion_pateo = 0  # -1: izquierda, 0: centro, 1: derecha
        self.fuerza_pateo = 0
        
    def dibujar(self, surface):
        # Dibujar jugador
        pygame.draw.rect(surface, AZUL, (self.x, self.y, self.width, self.height))
        
        # Animación de patear
        if self.animacion_patear:
            pierna_x = self.x + 30 + math.sin(self.frame_animacion) * 20
            pierna_y = self.y + 60 + math.cos(self.frame_animacion) * 10
            pygame.draw.line(surface, NEGRO, (self.x + 30, self.y + 60), (pierna_x, pierna_y), 5)
            self.frame_animacion += 0.5
            if self.frame_animacion >= math.pi:
                self.animacion_patear = False
                self.patear_pelota()
        else:
            pygame.draw.line(surface, NEGRO, (self.x + 30, self.y + 60), (self.x + 50, self.y + 70), 5)
        
        # Cabeza
        pygame.draw.circle(surface, (255, 200, 150), (self.x + 20, self.y - 10), 15)
        
        # Dibujar pelota si está activa
        if self.pelota_activa:
            pygame.draw.circle(surface, BLANCO, (int(self.pelota_x), int(self.pelota_y)), 10)
            pygame.draw.polygon(surface, NEGRO, [
                (self.pelota_x, self.pelota_y - 10),
                (self.pelota_x + 5, self.pelota_y - 5),
                (self.pelota_x + 10, self.pelota_y),
                (self.pelota_x + 5, self.pelota_y + 5),
                (self.pelota_x, self.pelota_y + 10),
                (self.pelota_x - 5, self.pelota_y + 5),
                (self.pelota_x - 10, self.pelota_y),
                (self.pelota_x - 5, self.pelota_y - 5)
            ], 1)
    
    def iniciar_pateo(self, direccion, fuerza):
        self.animacion_patear = True
        self.frame_animacion = 0
        self.direccion_pateo = direccion
        self.fuerza_pateo = fuerza
        self.pelota_activa = True
        self.pelota_x = self.x + 50
        self.pelota_y = self.y + 20
    
    def patear_pelota(self):
        self.pelota_vel_x = 10 + self.fuerza_pateo * 5
        self.pelota_vel_y = -8 - self.fuerza_pateo * 2
        
        # Aplicar dirección
        self.pelota_vel_x += self.direccion_pateo * (5 + self.fuerza_pateo * 2)
    
    def actualizar_pelota(self):
        if self.pelota_activa:
            self.pelota_x += self.pelota_vel_x
            self.pelota_y += self.pelota_vel_y
            self.pelota_vel_y += 0.5  # Gravedad
            
            # Rebote en el suelo
            if self.pelota_y > HEIGHT - 30:
                self.pelota_y = HEIGHT - 30
                self.pelota_vel_y = -self.pelota_vel_y * 0.7
                self.pelota_vel_x *= 0.9
    
    def resetear(self):
        self.pelota_activa = False
        self.animacion_patear = False
        self.frame_animacion = 0

# Clase para el arco
class Arco:
    def __init__(self):
        self.x = WIDTH - 200
        self.y = HEIGHT - 250
        self.ancho = 120
        self.alto = 180
        self.areas = {
            "izquierda": pygame.Rect(self.x, self.y + 50, 40, 80),
            "centro": pygame.Rect(self.x + 40, self.y + 50, 40, 80),
            "derecha": pygame.Rect(self.x + 80, self.y + 50, 40, 80)
        }
    
    def dibujar(self, surface):
        # Dibujar arco
        pygame.draw.rect(surface, BLANCO, (self.x, self.y, self.ancho, self.alto), 3)
        
        # Dibujar áreas (para debug, puedes comentar estas líneas)
        # pygame.draw.rect(surface, (255, 0, 0, 100), self.areas["izquierda"], 1)
        # pygame.draw.rect(surface, (0, 255, 0, 100), self.areas["centro"], 1)
        # pygame.draw.rect(surface, (0, 0, 255, 100), self.areas["derecha"], 1)
        
        # Red
        pygame.draw.rect(surface, BLANCO, (self.x - 10, self.y, 10, self.alto))
        for i in range(10):
            y_pos = self.y + i * (self.alto // 10)
            pygame.draw.line(surface, BLANCO, (self.x - 10, y_pos), (self.x, y_pos))
    
    def verificar_gol(self, pelota_x, pelota_y):
        # Verificar si la pelota entró en el área del arco
        if (self.x <= pelota_x <= self.x + self.ancho and 
            self.y <= pelota_y <= self.y + self.alto):
            
            # Determinar en qué área entró
            for area, rect in self.areas.items():
                if rect.collidepoint(pelota_x, pelota_y):
                    return area
            return "afuera"  # Entró pero no en área específica
        return "no_gol"

# Clase para botones con efectos visuales
class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, text_color=BLANCO, border_radius=15):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_radius = border_radius
        self.is_hovered = False
        self.shadow_offset = 5
        
    def draw(self, surface):
        # Dibujar sombra
        shadow_rect = pygame.Rect(
            self.rect.x + self.shadow_offset,
            self.rect.y + self.shadow_offset,
            self.rect.width,
            self.rect.height
        )
        pygame.draw.rect(surface, GRIS_OSCURO, shadow_rect, border_radius=self.border_radius)
        
        # Dibujar botón
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=self.border_radius)
        
        # Borde del botón
        pygame.draw.rect(surface, AMARILLO, self.rect, 2, border_radius=self.border_radius)
        
        # Texto del botón
        text_surf = font_medium.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        return self.is_hovered
        
    def is_clicked(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(pos)
        return False

# Clase para el juego de probabilidades
class JuegoProbabilidades:
    def __init__(self):
        self.estado = "menu"
        self.puntos = 0
        self.nivel = 1
        self.pregunta_actual = 0
        self.respuesta_correcta = None
        self.explicacion = ""
        self.tiempo_inicio = 0
        self.tiempo_limite = 45
        self.tiempo_restante = self.tiempo_limite
        
        # Elementos del mini-juego de penales
        self.jugador = Jugador()
        self.arco = Arco()
        self.mostrar_minijuego = False
        self.resultado_minijuego = None
        self.opcion_seleccionada = None
        
        # Definir preguntas sobre eventos históricos de Boca
        self.preguntas = [
            {
                "evento": "Primer Campeón Profesional - 1931",
                "pregunta": "¿Cuál era la probabilidad a priori de que Boca gane el primer torneo profesional?",
                "opciones": ["15% - Equipo nuevo", "40% - Buen plantel", "65% - Favorito", "85% - Casi seguro"],
                "correcta": 2,
                "tipo": "a priori",
                "explicacion": "Boca era uno de los favoritos con un 65% de probabilidad por su buen plantel.",
                "direccion_pateo": 0  # centro
            },
            {
                "evento": "Primera Copa Libertadores - 1977",
                "pregunta": "Tras ganar el partido de ida 1-0, ¿cuál era la probabilidad a posteriori de ganar la final?",
                "opciones": ["50% - Todo puede pasar", "70% - Ventaja importante", "85% - Casi campeón", "95% - Casi seguro"],
                "correcta": 2,
                "tipo": "a posteriori", 
                "explicacion": "Con la ventaja del partido de ida, la probabilidad subió al 85%.",
                "direccion_pateo": 1  # derecha
            },
            {
                "evento": "Boca vs River 1981 - Maradona",
                "pregunta": "Según tu opinión subjetiva, ¿qué probabilidad tenía Maradona de hacer un gol?",
                "opciones": ["30% - Buen jugador", "60% - Figura del partido", "80% - Maradona es Maradona", "95% - Casi seguro"],
                "correcta": None,
                "tipo": "subjetiva",
                "explicacion": "¡Tu opinión es válida! Maradona anotó en ese histórico partido.",
                "direccion_pateo": -1  # izquierda
            },
            {
                "evento": "Copa Libertadores 2003 - Era Bianchi",
                "pregunta": "¿Probabilidad del evento compuesto 'Ganar Libertadores Y Intercontinental'?",
                "opciones": ["20% - Muy difícil", "35% - Equipo sólido", "50% - Buen momento", "70% - Favorito claro"],
                "correcta": 1,
                "tipo": "compuesto",
                "explicacion": "La probabilidad conjunta era del 35%, ¡y lo lograron!",
                "direccion_pateo": 0  # centro
            },
            {
                "evento": "Superliga 2019-2020 - Gol de Tevez",
                "pregunta": "Al minuto 85 empatado 1-1, ¿probabilidad a posteriori de ganar?",
                "opciones": ["25% - Poco tiempo", "45% - Presión local", "65% - Jugadas peligrosas", "80% - Historial positivo"],
                "correcta": 2,
                "tipo": "a posteriori",
                "explicacion": "Con las jugadas de peligro, la probabilidad era del 65%. ¡Y Tevez no defraudó!",
                "direccion_pateo": 1  # derecha
            },
            {
                "evento": "Despedida de Riquelme - Último Partido",
                "pregunta": "¿Probabilidad de que Riquelme anote en su despedida?",
                "opciones": ["40% - Emocional", "60% - Clase mundial", "75% - Partido preparado", "90% - El ídolo no falla"],
                "correcta": 3,
                "tipo": "subjetiva",
                "explicacion": "¡Los ídolos no fallan! Riquelme cerró su carrera con un gol.",
                "direccion_pateo": -1  # izquierda
            }
        ]
        
        # Crear botones
        self.botones_menu = [
            Button(WIDTH//2 - 100, 300, 200, 50, "JUGAR", AZUL, (0, 80, 180)),
            Button(WIDTH//2 - 100, 370, 200, 50, "INSTRUCCIONES", AZUL, (0, 80, 180)),
            Button(WIDTH//2 - 100, 440, 200, 50, "SALIR", AZUL, (0, 80, 180))
        ]
        
        self.botones_pregunta = []
        for i in range(4):
            self.botones_pregunta.append(
                Button(WIDTH//2 - 200, 400 + i*70, 400, 50, "", AZUL, (0, 80, 180))
            )
            
        self.boton_continuar = Button(WIDTH//2 - 100, 600, 200, 50, "CONTINUAR", VERDE, (0, 150, 0))
        self.boton_menu = Button(WIDTH//2 - 100, 600, 200, 50, "VOLVER AL MENÚ", AZUL, (0, 80, 180))
        self.boton_patear = Button(WIDTH//2 - 100, 500, 200, 50, "PATEAR PENAL", AMARILLO, (255, 225, 0), NEGRO)
        
    def iniciar_juego(self):
        self.estado = "juego"
        self.puntos = 0
        self.nivel = 1
        self.pregunta_actual = 0
        self.tiempo_inicio = pygame.time.get_ticks()
        self.siguiente_pregunta()
        
    def siguiente_pregunta(self):
        if self.pregunta_actual < len(self.preguntas):
            pregunta = self.preguntas[self.pregunta_actual]
            
            # Actualizar texto de los botones de opciones
            for i, boton in enumerate(self.botones_pregunta):
                boton.text = pregunta["opciones"][i]
                
            self.respuesta_correcta = pregunta["correcta"]
            self.explicacion = pregunta["explicacion"]
            self.tiempo_restante = self.tiempo_limite
            self.tiempo_inicio = pygame.time.get_ticks()
            self.mostrar_minijuego = False
            self.resultado_minijuego = None
            self.jugador.resetear()
        else:
            self.estado = "resultado"
    
    def iniciar_minijuego(self, opcion_index):
        self.mostrar_minijuego = True
        self.opcion_seleccionada = opcion_index
        pregunta = self.preguntas[self.pregunta_actual]
        
        # Mapear opción a dirección y fuerza del pateo
        direcciones = [-1, 0, 1, -1]  # Asignar direcciones a las opciones
        fuerzas = [1, 2, 3, 1]  # Fuerza del pateo
        
        self.jugador.iniciar_pateo(direcciones[opcion_index], fuerzas[opcion_index])
    
    def verificar_respuesta(self, indice):
        pregunta = self.preguntas[self.pregunta_actual]
        
        # Iniciar mini-juego de penal
        self.iniciar_minijuego(indice)
        return  # La verificación real se hace después del mini-juego
    
    def verificar_resultado_minijuego(self):
        if not self.mostrar_minijuego or self.resultado_minijuego is None:
            return
            
        pregunta = self.preguntas[self.pregunta_actual]
        direccion_correcta = pregunta["direccion_pateo"]
        
        # Para probabilidad subjetiva, todas las respuestas son correctas
        if pregunta["tipo"] == "subjetiva":
            self.puntos += 10
            self.explicacion = f"¡GOLAZO! {pregunta['explicacion']} +10 puntos"
        elif self.resultado_minijuego == ["izquierda", "centro", "derecha"][direccion_correcta + 1]:
            self.puntos += 10
            self.explicacion = f"¡GOOL! {pregunta['explicacion']} +10 puntos"
        else:
            self.explicacion = f"¡Erró el penal! {pregunta['explicacion']}"
            
        self.estado = "explicacion"
        
    def actualizar_minijuego(self):
        if self.mostrar_minijuego:
            self.jugador.actualizar_pelota()
            
            # Verificar si la pelota llegó al arco
            if self.jugador.pelota_activa and self.jugador.pelota_x > WIDTH - 250:
                resultado = self.arco.verificar_gol(self.jugador.pelota_x, self.jugador.pelota_y)
                self.resultado_minijuego = resultado
                self.verificar_resultado_minijuego()
                
            # Si la pelota sale de pantalla
            if self.jugador.pelota_x > WIDTH + 50 or self.jugador.pelota_y > HEIGHT + 50:
                self.resultado_minijuego = "afuera"
                self.verificar_resultado_minijuego()
        
    def actualizar_tiempo(self):
        if self.estado == "juego" and not self.mostrar_minijuego:
            tiempo_transcurrido = (pygame.time.get_ticks() - self.tiempo_inicio) // 1000
            self.tiempo_restante = max(0, self.tiempo_limite - tiempo_transcurrido)
            
            if self.tiempo_restante == 0:
                self.explicacion = "¡Tiempo agotado! " + self.preguntas[self.pregunta_actual]["explicacion"]
                self.estado = "explicacion"
        
    def dibujar_fondo_cancha(self):
        # Césped
        screen.fill(VERDE_CESPED)
        
        # Líneas de la cancha
        pygame.draw.rect(screen, BLANCO, (50, 50, WIDTH-100, HEIGHT-100), 3)
        
        # Círculo central
        pygame.draw.circle(screen, BLANCO, (WIDTH//2, HEIGHT//2), 70, 3)
        
        # Línea central
        pygame.draw.line(screen, BLANCO, (WIDTH//2, 50), (WIDTH//2, HEIGHT-50), 3)
        
        # Áreas
        pygame.draw.rect(screen, BLANCO, (50, HEIGHT//2 - 100, 100, 200), 3)
        pygame.draw.rect(screen, BLANCO, (WIDTH-150, HEIGHT//2 - 100, 100, 200), 3)
        
    def dibujar_menu(self):
        self.dibujar_fondo_cancha()
        
        # Panel semi-transparente
        panel = pygame.Surface((600, 400), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 180))
        screen.blit(panel, (WIDTH//2 - 300, 100))
        
        # Título
        titulo = font_large.render("BOCA JUNIORS - HISTORIA Y PROBABILIDADES", True, AMARILLO)
        screen.blit(titulo, (WIDTH//2 - titulo.get_width()//2, 120))
        
        # Logo de Boca (simplificado)
        pygame.draw.circle(screen, AZUL, (WIDTH//2, 220), 40)
        pygame.draw.circle(screen, AMARILLO, (WIDTH//2, 220), 30)
        
        # Dibujar botones del menú
        for boton in self.botones_menu:
            boton.draw(screen)
            
    def dibujar_instrucciones(self):
        self.dibujar_fondo_cancha()
        
        # Panel semi-transparente
        panel = pygame.Surface((800, 500), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 180))
        screen.blit(panel, (WIDTH//2 - 400, 50))
        
        # Título
        titulo = font_large.render("INSTRUCCIONES", True, AMARILLO)
        screen.blit(titulo, (WIDTH//2 - titulo.get_width()//2, 70))
        
        # Texto de instrucciones
        instrucciones = [
            "• Responde preguntas sobre eventos históricos de Boca Juniors",
            "• Tipos de probabilidad:",
            "  - A priori: Basada en datos históricos antes del evento",
            "  - A posteriori: Después de observar nueva información", 
            "  - Subjetiva: Basada en tu opinión personal",
            "  - Evento compuesto: Combinación de eventos",
            "• Selecciona una respuesta y patea el penal hacia esa dirección",
            "• Si pateas hacia la dirección correcta: ¡GOL! +10 puntos",
            "• Para probabilidad subjetiva: ¡Siempre es gol!",
            "• Tienes 45 segundos por pregunta",
            "• ¡Diviértete reviviendo la historia de Boca!"
        ]
        
        for i, linea in enumerate(instrucciones):
            texto = font_small.render(linea, True, BLANCO)
            screen.blit(texto, (150, 150 + i*35))
            
        # Botón para volver al menú
        self.boton_menu.draw(screen)
        
    def dibujar_juego(self):
        self.dibujar_fondo_cancha()
        
        if self.mostrar_minijuego:
            # Dibujar mini-juego de penales
            self.arco.dibujar(screen)
            self.jugador.dibujar(screen)
            
            # Instrucción
            instruccion = font_medium.render("¡Patea el penal hacia tu respuesta!", True, AMARILLO)
            screen.blit(instruccion, (WIDTH//2 - instruccion.get_width()//2, 100))
            
        else:
            # Panel semi-transparente para la pregunta
            panel = pygame.Surface((900, 300), pygame.SRCALPHA)
            panel.fill((0, 0, 0, 180))
            screen.blit(panel, (WIDTH//2 - 450, 100))
            
            # Información superior
            nivel_texto = font_medium.render(f"Evento Histórico: {self.nivel}/6", True, AMARILLO)
            puntos_texto = font_medium.render(f"Puntos: {self.puntos}", True, AMARILLO)
            tiempo_texto = font_medium.render(f"Tiempo: {self.tiempo_restante}s", True, AMARILLO)
            
            screen.blit(nivel_texto, (50, 20))
            screen.blit(puntos_texto, (WIDTH - puntos_texto.get_width() - 50, 20))
            screen.blit(tiempo_texto, (WIDTH//2 - tiempo_texto.get_width()//2, 20))
            
            # Barra de tiempo
            pygame.draw.rect(screen, GRIS_OSCURO, (WIDTH//2 - 150, 60, 300, 20), border_radius=10)
            pygame.draw.rect(screen, VERDE, (WIDTH//2 - 150, 60, 300 * (self.tiempo_restante / self.tiempo_limite), 20), border_radius=10)
            
            # Evento histórico
            pregunta = self.preguntas[self.pregunta_actual]
            evento_texto = font_large.render(pregunta["evento"], True, AMARILLO)
            screen.blit(evento_texto, (WIDTH//2 - evento_texto.get_width()//2, 120))
            
            # Pregunta
            pregunta_texto = font_medium.render(pregunta["pregunta"], True, BLANCO)
            screen.blit(pregunta_texto, (WIDTH//2 - pregunta_texto.get_width()//2, 170))
            
            # Tipo de probabilidad
            tipo_texto = font_small.render(f"Tipo: Probabilidad {pregunta['tipo'].upper()}", True, AMARILLO)
            screen.blit(tipo_texto, (WIDTH//2 - tipo_texto.get_width()//2, 220))
            
            # Opciones
            for boton in self.botones_pregunta:
                boton.draw(screen)
                
    def dibujar_explicacion(self):
        self.dibujar_fondo_cancha()
        
        # Panel semi-transparente
        panel = pygame.Surface((800, 400), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 180))
        screen.blit(panel, (WIDTH//2 - 400, 100))
        
        # Título
        titulo = font_large.render("RESULTADO", True, AMARILLO)
        screen.blit(titulo, (WIDTH//2 - titulo.get_width()//2, 120))
        
        # Explicación
        lineas = self.explicacion.split(' ')
        texto_actual = ""
        y_pos = 200
        
        for palabra in lineas:
            prueba_texto = texto_actual + " " + palabra if texto_actual else palabra
            if font_medium.size(prueba_texto)[0] < WIDTH - 200:
                texto_actual = prueba_texto
            else:
                texto_linea = font_medium.render(texto_actual, True, BLANCO)
                screen.blit(texto_linea, (WIDTH//2 - texto_linea.get_width()//2, y_pos))
                y_pos += 40
                texto_actual = palabra
                
        if texto_actual:
            texto_linea = font_medium.render(texto_actual, True, BLANCO)
            screen.blit(texto_linea, (WIDTH//2 - texto_linea.get_width()//2, y_pos))
        
        # Botón continuar
        self.boton_continuar.draw(screen)
        
    def dibujar_resultado(self):
        self.dibujar_fondo_cancha()
        
        # Panel semi-transparente
        panel = pygame.Surface((600, 400), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 180))
        screen.blit(panel, (WIDTH//2 - 300, 100))
        
        # Título
        titulo = font_large.render("¡FINAL DEL JUEGO!", True, AMARILLO)
        screen.blit(titulo, (WIDTH//2 - titulo.get_width()//2, 120))
        
        # Puntos
        puntos_texto = font_large.render(f"Puntos obtenidos: {self.puntos}/60", True, BLANCO)
        screen.blit(puntos_texto, (WIDTH//2 - puntos_texto.get_width()//2, 200))
        
        # Calificación
        if self.puntos >= 50:
            calificacion = "¡ÍDOLO BOSTERO! Eres un experto en la historia de Boca"
            color = AMARILLO
        elif self.puntos >= 40:
            calificacion = "¡EXCELENTE! Conoces muy bien al Xeneize"
            color = VERDE
        elif self.puntos >= 30:
            calificacion = "¡BUEN TRABAJO! Eres un buen hincha de Boca"
            color = BLANCO
        else:
            calificacion = "Sigue aprendiendo sobre la gloriosa historia de Boca"
            color = ROJO
            
        calificacion_texto = font_medium.render(calificacion, True, color)
        screen.blit(calificacion_texto, (WIDTH//2 - calificacion_texto.get_width()//2, 280))
        
        # Botón para volver al menú
        self.boton_menu.draw(screen)
        
    def dibujar(self):
        if self.estado == "menu":
            self.dibujar_menu()
        elif self.estado == "instrucciones":
            self.dibujar_instrucciones()
        elif self.estado == "juego":
            self.dibujar_juego()
        elif self.estado == "explicacion":
            self.dibujar_explicacion()
        elif self.estado == "resultado":
            self.dibujar_resultado()

# Función principal
def main():
    juego = JuegoProbabilidades()
    clock = pygame.time.Clock()
    running = True
    
    while running:
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            # Manejo de clics en botones según el estado
            if juego.estado == "menu":
                for i, boton in enumerate(juego.botones_menu):
                    boton.check_hover(mouse_pos)
                    if boton.is_clicked(mouse_pos, event):
                        if i == 0:  # JUGAR
                            juego.iniciar_juego()
                        elif i == 1:  # INSTRUCCIONES
                            juego.estado = "instrucciones"
                        elif i == 2:  # SALIR
                            running = False
                            
            elif juego.estado == "instrucciones":
                juego.boton_menu.check_hover(mouse_pos)
                if juego.boton_menu.is_clicked(mouse_pos, event):
                    juego.estado = "menu"
                    
            elif juego.estado == "juego":
                if not juego.mostrar_minijuego:
                    for i, boton in enumerate(juego.botones_pregunta):
                        boton.check_hover(mouse_pos)
                        if boton.is_clicked(mouse_pos, event):
                            juego.verificar_respuesta(i)
                else:
                    # En el mini-juego, cualquier clic patea la pelota
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if not juego.jugador.animacion_patear:
                            juego.jugador.iniciar_pateo(
                                juego.jugador.direccion_pateo, 
                                juego.jugador.fuerza_pateo
                            )
                        
            elif juego.estado == "explicacion":
                juego.boton_continuar.check_hover(mouse_pos)
                if juego.boton_continuar.is_clicked(mouse_pos, event):
                    juego.pregunta_actual += 1
                    juego.nivel += 1
                    if juego.pregunta_actual < len(juego.preguntas):
                        juego.estado = "juego"
                        juego.siguiente_pregunta()
                    else:
                        juego.estado = "resultado"
                        
            elif juego.estado == "resultado":
                juego.boton_menu.check_hover(mouse_pos)
                if juego.boton_menu.is_clicked(mouse_pos, event):
                    juego.estado = "menu"
        
        # Actualizar tiempo y mini-juego
        juego.actualizar_tiempo()
        juego.actualizar_minijuego()
        
        # Dibujar todo
        juego.dibujar()
        
        # Actualizar pantalla
        pygame.display.flip()
        clock.tick(60)
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()