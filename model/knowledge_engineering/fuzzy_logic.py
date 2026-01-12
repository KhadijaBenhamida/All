"""
Fuzzy Logic System for Weather Severity Classification.

Uses scikit-fuzzy to implement linguistic variables and fuzzy inference rules
for more human-like weather severity assessment.
"""

import numpy as np
try:
    import skfuzzy as fuzz
    from skfuzzy import control as ctrl
    FUZZY_AVAILABLE = True
except ImportError:
    FUZZY_AVAILABLE = False
    print("Warning: scikit-fuzzy not installed. Fuzzy logic features disabled.")
    print("Install with: pip install scikit-fuzzy")


class WeatherFuzzySystem:
    """Fuzzy logic system for weather severity classification using linguistic variables."""
    
    def __init__(self):
        if not FUZZY_AVAILABLE:
            raise ImportError("scikit-fuzzy is required. Install with: pip install scikit-fuzzy")
        
        # Define fuzzy variables
        self.temperature = ctrl.Antecedent(np.arange(-10, 51, 1), 'temperature')
        self.wind_speed = ctrl.Antecedent(np.arange(0, 41, 1), 'wind_speed')
        self.precipitation = ctrl.Antecedent(np.arange(0, 201, 1), 'precipitation')
        self.severity = ctrl.Consequent(np.arange(0, 101, 1), 'severity')
        
        # Define membership functions
        self._define_temperature_membership()
        self._define_wind_membership()
        self._define_precipitation_membership()
        self._define_severity_membership()
        
        # Define rules
        self._define_fuzzy_rules()
        
        # Create control system
        self.control_system = ctrl.ControlSystem(self.rules)
        self.simulator = ctrl.ControlSystemSimulation(self.control_system)
    
    def _define_temperature_membership(self):
        """Define temperature fuzzy sets with linguistic labels."""
        self.temperature['very_cold'] = fuzz.trimf(self.temperature.universe, [-10, -10, 5])
        self.temperature['cold'] = fuzz.trimf(self.temperature.universe, [0, 10, 20])
        self.temperature['moderate'] = fuzz.trimf(self.temperature.universe, [15, 22, 30])
        self.temperature['hot'] = fuzz.trimf(self.temperature.universe, [25, 35, 40])
        self.temperature['very_hot'] = fuzz.trimf(self.temperature.universe, [35, 50, 50])
    
    def _define_wind_membership(self):
        """Define wind speed fuzzy sets."""
        self.wind_speed['calm'] = fuzz.trimf(self.wind_speed.universe, [0, 0, 5])
        self.wind_speed['light'] = fuzz.trimf(self.wind_speed.universe, [3, 8, 12])
        self.wind_speed['moderate'] = fuzz.trimf(self.wind_speed.universe, [10, 15, 20])
        self.wind_speed['strong'] = fuzz.trimf(self.wind_speed.universe, [18, 25, 30])
        self.wind_speed['very_strong'] = fuzz.trimf(self.wind_speed.universe, [28, 40, 40])
    
    def _define_precipitation_membership(self):
        """Define precipitation fuzzy sets."""
        self.precipitation['none'] = fuzz.trimf(self.precipitation.universe, [0, 0, 1])
        self.precipitation['light'] = fuzz.trimf(self.precipitation.universe, [0, 5, 15])
        self.precipitation['moderate'] = fuzz.trimf(self.precipitation.universe, [10, 25, 50])
        self.precipitation['heavy'] = fuzz.trimf(self.precipitation.universe, [40, 75, 120])
        self.precipitation['extreme'] = fuzz.trimf(self.precipitation.universe, [100, 200, 200])
    
    def _define_severity_membership(self):
        """Define severity output fuzzy sets."""
        self.severity['minimal'] = fuzz.trimf(self.severity.universe, [0, 0, 25])
        self.severity['low'] = fuzz.trimf(self.severity.universe, [15, 35, 50])
        self.severity['moderate'] = fuzz.trimf(self.severity.universe, [40, 55, 70])
        self.severity['high'] = fuzz.trimf(self.severity.universe, [60, 75, 85])
        self.severity['extreme'] = fuzz.trimf(self.severity.universe, [80, 100, 100])
    
    def _define_fuzzy_rules(self):
        """Define fuzzy inference rules for weather severity assessment."""
        self.rules = [
            # Extreme heat rules
            ctrl.Rule(self.temperature['very_hot'] & self.wind_speed['calm'], 
                     self.severity['extreme']),
            ctrl.Rule(self.temperature['very_hot'] & self.wind_speed['light'], 
                     self.severity['high']),
            ctrl.Rule(self.temperature['hot'] & self.wind_speed['calm'], 
                     self.severity['high']),
            
            # Cold weather rules
            ctrl.Rule(self.temperature['very_cold'] & self.wind_speed['strong'], 
                     self.severity['extreme']),
            ctrl.Rule(self.temperature['very_cold'] & self.wind_speed['moderate'], 
                     self.severity['high']),
            ctrl.Rule(self.temperature['cold'] & self.wind_speed['very_strong'], 
                     self.severity['high']),
            
            # Heavy precipitation rules
            ctrl.Rule(self.precipitation['extreme'] & self.wind_speed['strong'], 
                     self.severity['extreme']),
            ctrl.Rule(self.precipitation['extreme'] & self.wind_speed['moderate'], 
                     self.severity['high']),
            ctrl.Rule(self.precipitation['heavy'] & self.wind_speed['strong'], 
                     self.severity['high']),
            ctrl.Rule(self.precipitation['heavy'] & self.wind_speed['moderate'], 
                     self.severity['moderate']),
            
            # Moderate/good conditions
            ctrl.Rule(self.temperature['moderate'] & self.wind_speed['light'] & 
                     self.precipitation['none'], 
                     self.severity['minimal']),
            ctrl.Rule(self.temperature['moderate'] & self.wind_speed['calm'] & 
                     self.precipitation['light'], 
                     self.severity['low']),
            
            # Mixed dangerous conditions
            ctrl.Rule(self.temperature['very_hot'] & self.precipitation['heavy'], 
                     self.severity['high']),
            ctrl.Rule(self.temperature['very_cold'] & self.precipitation['moderate'], 
                     self.severity['moderate']),
        ]
    
    def evaluate_weather_severity(self, temperature, wind_speed, precipitation):
        """
        Evaluate weather severity using fuzzy logic.
        
        Args:
            temperature (float): Temperature in °C
            wind_speed (float): Wind speed in m/s
            precipitation (float): Precipitation in mm
            
        Returns:
            dict: {
                'severity_score': float (0-100),
                'severity_label': str (MINIMAL|LOW|MODERATE|HIGH|EXTREME),
                'linguistic_description': str,
                'fuzzy_memberships': dict
            }
        """
        try:
            # Clip inputs to valid ranges
            temperature = np.clip(temperature, -10, 50)
            wind_speed = np.clip(wind_speed, 0, 40)
            precipitation = np.clip(precipitation, 0, 200)
            
            # Set inputs
            self.simulator.input['temperature'] = temperature
            self.simulator.input['wind_speed'] = wind_speed
            self.simulator.input['precipitation'] = precipitation
            
            # Compute output
            self.simulator.compute()
            severity_score = self.simulator.output['severity']
            
            # Determine linguistic label and description
            if severity_score < 25:
                label = "MINIMAL"
                description = "Weather conditions are safe and comfortable"
                color = "green"
            elif severity_score < 50:
                label = "LOW"
                description = "Minor weather inconveniences possible"
                color = "blue"
            elif severity_score < 70:
                label = "MODERATE"
                description = "Moderate weather conditions, take precautions"
                color = "yellow"
            elif severity_score < 85:
                label = "HIGH"
                description = "Severe weather conditions, avoid outdoor activities"
                color = "orange"
            else:
                label = "EXTREME"
                description = "Dangerous weather conditions, stay indoors"
                color = "red"
            
            # Get fuzzy memberships for transparency
            fuzzy_memberships = self._get_fuzzy_memberships(temperature, wind_speed, precipitation)
            
            return {
                'severity_score': round(severity_score, 2),
                'severity_label': label,
                'linguistic_description': description,
                'color': color,
                'fuzzy_memberships': fuzzy_memberships
            }
        
        except Exception as e:
            # Fallback to simple rule-based if fuzzy logic fails
            return self._simple_fallback(temperature, wind_speed, precipitation, str(e))
    
    def _get_fuzzy_memberships(self, temperature, wind_speed, precipitation):
        """Get membership degrees for each fuzzy set (for transparency)."""
        memberships = {}
        
        # Temperature memberships
        memberships['temperature'] = {
            'very_cold': float(fuzz.interp_membership(self.temperature.universe, 
                                                      self.temperature['very_cold'].mf, temperature)),
            'cold': float(fuzz.interp_membership(self.temperature.universe, 
                                                 self.temperature['cold'].mf, temperature)),
            'moderate': float(fuzz.interp_membership(self.temperature.universe, 
                                                     self.temperature['moderate'].mf, temperature)),
            'hot': float(fuzz.interp_membership(self.temperature.universe, 
                                                self.temperature['hot'].mf, temperature)),
            'very_hot': float(fuzz.interp_membership(self.temperature.universe, 
                                                     self.temperature['very_hot'].mf, temperature)),
        }
        
        # Wind memberships
        memberships['wind_speed'] = {
            'calm': float(fuzz.interp_membership(self.wind_speed.universe, 
                                                 self.wind_speed['calm'].mf, wind_speed)),
            'light': float(fuzz.interp_membership(self.wind_speed.universe, 
                                                  self.wind_speed['light'].mf, wind_speed)),
            'moderate': float(fuzz.interp_membership(self.wind_speed.universe, 
                                                     self.wind_speed['moderate'].mf, wind_speed)),
            'strong': float(fuzz.interp_membership(self.wind_speed.universe, 
                                                   self.wind_speed['strong'].mf, wind_speed)),
            'very_strong': float(fuzz.interp_membership(self.wind_speed.universe, 
                                                        self.wind_speed['very_strong'].mf, wind_speed)),
        }
        
        # Precipitation memberships
        memberships['precipitation'] = {
            'none': float(fuzz.interp_membership(self.precipitation.universe, 
                                                 self.precipitation['none'].mf, precipitation)),
            'light': float(fuzz.interp_membership(self.precipitation.universe, 
                                                  self.precipitation['light'].mf, precipitation)),
            'moderate': float(fuzz.interp_membership(self.precipitation.universe, 
                                                     self.precipitation['moderate'].mf, precipitation)),
            'heavy': float(fuzz.interp_membership(self.precipitation.universe, 
                                                  self.precipitation['heavy'].mf, precipitation)),
            'extreme': float(fuzz.interp_membership(self.precipitation.universe, 
                                                    self.precipitation['extreme'].mf, precipitation)),
        }
        
        return memberships
    
    def _simple_fallback(self, temperature, wind_speed, precipitation, error_msg):
        """Simple rule-based fallback if fuzzy logic fails."""
        score = 0
        
        # Temperature contribution
        if temperature > 40:
            score += 40
        elif temperature > 35:
            score += 30
        elif temperature < 5:
            score += 35
        elif temperature < 10:
            score += 25
        
        # Wind contribution
        if wind_speed > 25:
            score += 30
        elif wind_speed > 20:
            score += 20
        
        # Precipitation contribution
        if precipitation > 100:
            score += 30
        elif precipitation > 50:
            score += 20
        
        score = min(score, 100)
        
        if score < 25:
            label = "MINIMAL"
        elif score < 50:
            label = "LOW"
        elif score < 70:
            label = "MODERATE"
        elif score < 85:
            label = "HIGH"
        else:
            label = "EXTREME"
        
        return {
            'severity_score': score,
            'severity_label': label,
            'linguistic_description': f"Fallback assessment (fuzzy error: {error_msg})",
            'color': 'gray',
            'fuzzy_memberships': {}
        }


# Convenience function for quick evaluation
def evaluate_weather(temperature, wind_speed, precipitation):
    """
    Quick evaluation function without maintaining state.
    
    Args:
        temperature (float): Temperature in °C
        wind_speed (float): Wind speed in m/s  
        precipitation (float): Precipitation in mm
        
    Returns:
        dict: Severity assessment with fuzzy logic
    """
    if not FUZZY_AVAILABLE:
        return {
            'severity_score': 0,
            'severity_label': 'UNKNOWN',
            'linguistic_description': 'Fuzzy logic not available',
            'error': 'scikit-fuzzy not installed'
        }
    
    fuzzy_system = WeatherFuzzySystem()
    return fuzzy_system.evaluate_weather_severity(temperature, wind_speed, precipitation)


if __name__ == '__main__':
    # Example usage and testing
    if FUZZY_AVAILABLE:
        print("🧠 Testing Fuzzy Logic System\n")
        
        fuzzy_system = WeatherFuzzySystem()
        
        # Test case 1: Extreme heat
        print("Test 1: Extreme Heat")
        result = fuzzy_system.evaluate_weather_severity(
            temperature=45,
            wind_speed=3,
            precipitation=0
        )
        print(f"  Score: {result['severity_score']}/100")
        print(f"  Label: {result['severity_label']}")
        print(f"  Description: {result['linguistic_description']}\n")
        
        # Test case 2: Heavy rain with wind
        print("Test 2: Storm (Heavy Rain + Wind)")
        result = fuzzy_system.evaluate_weather_severity(
            temperature=20,
            wind_speed=22,
            precipitation=120
        )
        print(f"  Score: {result['severity_score']}/100")
        print(f"  Label: {result['severity_label']}")
        print(f"  Description: {result['linguistic_description']}\n")
        
        # Test case 3: Pleasant weather
        print("Test 3: Pleasant Weather")
        result = fuzzy_system.evaluate_weather_severity(
            temperature=22,
            wind_speed=5,
            precipitation=0
        )
        print(f"  Score: {result['severity_score']}/100")
        print(f"  Label: {result['severity_label']}")
        print(f"  Description: {result['linguistic_description']}\n")
        
        # Test case 4: Cold with strong wind
        print("Test 4: Cold Spell with Wind")
        result = fuzzy_system.evaluate_weather_severity(
            temperature=2,
            wind_speed=20,
            precipitation=0
        )
        print(f"  Score: {result['severity_score']}/100")
        print(f"  Label: {result['severity_label']}")
        print(f"  Description: {result['linguistic_description']}")
    else:
        print("❌ scikit-fuzzy not available. Install with: pip install scikit-fuzzy")
