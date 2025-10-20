"""
Advanced Style Controller for MIDI Music Generation
Controls musical style by adjusting note probabilities and rhythmic patterns
"""

import numpy as np
import random

class StyleController:
    def __init__(self):
        # 🎵 Definición avanzada de estilos musicales
        self.styles = {
            'mario': {
                'name': 'Super Mario Bros',
                'description': 'Melodías saltarinas, progresiones I-V, ritmos rápidos',
                'preferred_notes': [60, 67, 69, 65, 72, 64],  # C4, G4, A4, F4, C5, E4
                'note_weights': {
                    60: 1.3,  # C4 - Tónica
                    67: 1.6,  # G4 - Dominante (muy característico de Mario)
                    69: 1.5,  # A4 - Submediante
                    65: 1.4,  # F4 - Subdominante
                    72: 1.2,  # C5 - Octava
                    64: 1.3   # E4 - Mediante
                },
                'rhythm_pattern': [0.25, 0.25, 0.5, 0.25, 0.25, 0.5],  # Patrón rítmico
                'preferred_intervals': [0, 7, 9, 5, 12, 4],  # Unisono, 5ta, 6ta, 4ta, 8va, 3ra
                'tempo_bias': 'fast',
                'velocity_range': (100, 127),  # Volumen más alto
                'articulation': 'staccato'  # Notas más cortas
            },
            
            'zelda': {
                'name': 'Legend of Zelda',
                'description': 'Música épica, notas sostenidas, progresiones IV-V-I',
                'preferred_notes': [67, 72, 74, 79, 76, 71],  # G4, C5, D5, G5, E5, B4
                'note_weights': {
                    67: 1.8,  # G4 - Tónica épica
                    72: 1.6,  # C5 - Subdominante
                    74: 1.5,  # D5 - Dominante
                    79: 1.7,  # G5 - Octava épica
                    76: 1.4,  # E5 - Relativa menor
                    71: 1.3   # B4 - Sensible
                },
                'rhythm_pattern': [1.0, 0.5, 0.5, 2.0, 1.0, 0.5],  # Ritmo majestuoso
                'preferred_intervals': [0, 12, 7, 5, 4, 9],  # Unisono, 8va, 5ta, 4ta, 3ra, 6ta
                'tempo_bias': 'medium',
                'velocity_range': (80, 110),  # Volumen medio
                'articulation': 'legato'  # Notas más largas
            },
            
            'megaman': {
                'name': 'Megaman',
                'description': 'Riffs rápidos, patrones cromáticos, energía alta',
                'preferred_notes': [64, 67, 72, 76, 79, 71],  # E4, G4, C5, E5, G5, B4
                'note_weights': {
                    64: 1.5,  # E4 - Característico
                    67: 1.4,  # G4 
                    72: 1.6,  # C5 - Fuerte
                    76: 1.5,  # E5 - Octava
                    79: 1.4,  # G5
                    71: 1.3   # B4 - Cromático
                },
                'rhythm_pattern': [0.125, 0.125, 0.25, 0.125, 0.125, 0.25],  # Muy rápido
                'preferred_intervals': [0, 4, 7, 3, 8, 1],  # Unisono, 3ra, 5ta, 3ra menor, 6ta, 2da
                'tempo_bias': 'fast',
                'velocity_range': (90, 127),  # Fuerte
                'articulation': 'staccato'
            },
            
            'epic': {
                'name': 'Épico',
                'description': 'Música dramática, progresiones poderosas, cambios dinámicos',
                'preferred_notes': [60, 65, 69, 72, 77, 74],  # C4, F4, A4, C5, F5, D5
                'note_weights': {
                    60: 1.4,  # C4 - Tónica
                    65: 1.6,  # F4 - Subdominante (épico)
                    69: 1.5,  # A4 - Relativa menor
                    72: 1.3,  # C5 - Octava
                    77: 1.4,  # F5 - Subdominante alta
                    74: 1.5   # D5 - Dominante
                },
                'rhythm_pattern': [2.0, 1.0, 1.0, 0.5, 0.5, 2.0],  # Lento y dramático
                'preferred_intervals': [0, 5, 7, 12, 4, 9],  # Unisono, 4ta, 5ta, 8va, 3ra, 6ta
                'tempo_bias': 'slow',
                'velocity_range': (70, 120),  # Dinámica variable
                'articulation': 'legato'
            },
            
            'happy': {
                'name': 'Feliz',
                'description': 'Melodías alegres, acordes mayores, ritmos constantes',
                'preferred_notes': [60, 64, 67, 72, 69, 65],  # C4, E4, G4, C5, A4, F4
                'note_weights': {
                    60: 1.3,  # C4 - Tónica
                    64: 1.5,  # E4 - Mediante mayor (alegre)
                    67: 1.4,  # G4 - Dominante
                    72: 1.3,  # C5 - Octava
                    69: 1.4,  # A4 - Submediante
                    65: 1.2   # F4 - Subdominante
                },
                'rhythm_pattern': [0.5, 0.5, 0.5, 0.5, 1.0, 0.5],  # Constante y alegre
                'preferred_intervals': [0, 4, 7, 12, 9, 5],  # Unisono, 3ra mayor, 5ta, 8va, 6ta, 4ta
                'tempo_bias': 'medium',
                'velocity_range': (90, 115),  # Medio-alto
                'articulation': 'normal'
            },
            
            'chiptune': {
                'name': 'Chiptune',
                'description': 'Sonido 8-bit clásico, melodías simples, pulsos rápidos',
                'preferred_notes': [60, 67, 72, 64, 69, 65],  # C4, G4, C5, E4, A4, F4
                'note_weights': {
                    60: 1.4,  # C4
                    67: 1.5,  # G4
                    72: 1.6,  # C5 - Agudo característico
                    64: 1.3,  # E4
                    69: 1.4,  # A4
                    65: 1.2   # F4
                },
                'rhythm_pattern': [0.25, 0.25, 0.25, 0.25, 0.25, 0.25],  # Muy constante
                'preferred_intervals': [0, 7, 12, 5, 4, 0],  # Unisono, 5ta, 8va, 4ta, 3ra
                'tempo_bias': 'fast',
                'velocity_range': (100, 127),  # Máximo volumen
                'articulation': 'staccato'
            }
        }
    
    def get_available_styles(self):
        """Retorna lista de estilos disponibles"""
        return list(self.styles.keys())
    
    def get_style_info(self, style_name):
        """Retorna información detallada de un estilo"""
        if style_name not in self.styles:
            return None
        return self.styles[style_name]
    
    def apply_style(self, predictions, style_name, intensity=1.0):
        """
        Aplica un estilo musical a las predicciones del modelo
        
        Args:
            predictions: Array de probabilidades del modelo (1, 129)
            style_name: Nombre del estilo a aplicar
            intensity: Intensidad del estilo (0.0 a 1.0)
        
        Returns:
            Array de probabilidades modificado
        """
        if style_name == 'general' or intensity == 0.0:
            return predictions  # Sin cambios
        
        if style_name not in self.styles:
            print(f"[!] Estilo '{style_name}' no encontrado. Usando 'general'.")
            return predictions
        
        style = self.styles[style_name]
        predictions_copy = np.copy(predictions)
        
        # 🎵 APLICAR PESOS DE NOTAS
        note_weights = style.get('note_weights', {})
        for note, base_boost in note_weights.items():
            if 0 <= note < predictions_copy.shape[1]:
                # Ajustar boost según intensidad
                effective_boost = 1.0 + (base_boost - 1.0) * intensity
                predictions_copy[0, note] *= effective_boost
        
        # 🎵 APLICAR SESGO INTERVÁLICO
        preferred_intervals = style.get('preferred_intervals', [])
        if preferred_intervals and random.random() < intensity:
            current_max_note = np.argmax(predictions[0])
            if current_max_note >= 0:  # No es silencio
                for interval in preferred_intervals:
                    target_note = current_max_note + interval
                    if 0 <= target_note < predictions_copy.shape[1]:
                        predictions_copy[0, target_note] *= (1.0 + 0.2 * intensity)
        
        # 🎵 NORMALIZAR (asegurar que suma = 1.0)
        predictions_copy = predictions_copy / np.sum(predictions_copy)
        
        return predictions_copy
    
    def get_rhythm_for_style(self, style_name, base_duration=0.25):
        """
        Obtiene un patrón rítmico para el estilo
        
        Args:
            style_name: Nombre del estilo
            base_duration: Duración base en segundos
        
        Returns:
            Duración de nota ajustada al estilo
        """
        if style_name not in self.styles:
            return base_duration
        
        style = self.styles[style_name]
        rhythm_pattern = style.get('rhythm_pattern', [base_duration])
        
        # Elegir duración aleatoria del patrón
        duration = random.choice(rhythm_pattern)
        
        # Ajustar según articulación
        articulation = style.get('articulation', 'normal')
        if articulation == 'staccato':
            duration *= 0.8  # 20% más corto
        elif articulation == 'legato':
            duration *= 1.2  # 20% más largo
        
        return duration * base_duration
    
    def get_tempo_bias(self, style_name):
        """Obtiene el sesgo de tempo para un estilo"""
        if style_name not in self.styles:
            return 'medium'
        return self.styles[style_name].get('tempo_bias', 'medium')
    
    def get_velocity_range(self, style_name):
        """Obtiene el rango de velocidad (volumen) para un estilo"""
        if style_name not in self.styles:
            return (90, 110)
        return self.styles[style_name].get('velocity_range', (90, 110))
    
    def analyze_melody_style(self, melody_notes):
        """
        Analiza una melodía y sugiere el estilo más apropiado
        
        Args:
            melody_notes: Lista de números MIDI (0-127)
        
        Returns:
            Diccionario con estilo sugerido y confianza
        """
        if not melody_notes:
            return {'style': 'general', 'confidence': 0.0}
        
        # Convertir a array numpy y eliminar silencios
        notes = np.array([n for n in melody_notes if n > 0])
        
        if len(notes) == 0:
            return {'style': 'general', 'confidence': 0.0}
        
        # Calcular características
        note_range = np.ptp(notes)  # Rango de notas
        note_density = len(notes) / len(melody_notes)  # Densidad de notas
        
        # Calcular intervalos
        intervals = np.diff(notes)
        interval_variety = len(np.unique(np.abs(intervals)))
        
        # Puntuar cada estilo
        style_scores = {}
        
        for style_name, style_info in self.styles.items():
            score = 0.0
            
            # Verificar notas preferidas
            preferred_notes = style_info.get('preferred_notes', [])
            common_notes = len(set(notes) & set(preferred_notes))
            score += common_notes * 0.1
            
            # Verificar rango característico
            tempo_bias = style_info.get('tempo_bias', 'medium')
            if tempo_bias == 'fast' and note_density > 0.7:
                score += 0.3
            elif tempo_bias == 'slow' and note_density < 0.4:
                score += 0.3
            elif tempo_bias == 'medium' and 0.4 <= note_density <= 0.7:
                score += 0.3
            
            style_scores[style_name] = score
        
        # Encontrar mejor estilo
        best_style = max(style_scores, key=style_scores.get)
        max_score = style_scores[best_style]
        
        # Normalizar confianza
        confidence = min(max_score / 2.0, 1.0)  # Máxima confianza 1.0
        
        return {
            'style': best_style,
            'confidence': confidence,
            'all_scores': style_scores
        }


# 🎹 Función de conveniencia para uso rápido
def create_style_controller():
    """Crea y retorna un controlador de estilos listo para usar"""
    return StyleController()


# 🧪 Ejemplo de uso
if __name__ == '__main__':
    # Probar el controlador de estilos
    controller = StyleController()
    
    print("🎵 ESTILOS DISPONIBLES:")
    for style in controller.get_available_styles():
        info = controller.get_style_info(style)
        print(f"  {style}: {info['name']} - {info['description']}")
    
    # Ejemplo de aplicación de estilo
    print("\n🎹 EJEMPLO DE APLICACIÓN:")
    sample_predictions = np.ones((1, 129)) / 129  # Distribución uniforme
    
    for test_style in ['mario', 'zelda', 'megaman']:
        styled_pred = controller.apply_style(sample_predictions, test_style)
        top_notes = np.argsort(styled_pred[0])[-5:][::-1]
        print(f"  {test_style}: Notas más probables: {top_notes}")