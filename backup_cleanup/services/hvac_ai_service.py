import os
import json
import logging
from groq import Groq

# Initialize Groq client
groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

class HVACAIService:
    """AI-powered HVAC quote generation and analysis service"""
    
    def __init__(self):
        self.alabama_regions = {
            'huntsville': {'labor_rate': 85, 'permit_cost': 150, 'tax_rate': 0.09},
            'madison': {'labor_rate': 88, 'permit_cost': 175, 'tax_rate': 0.09},
            'decatur': {'labor_rate': 78, 'permit_cost': 125, 'tax_rate': 0.085},
            'athens': {'labor_rate': 75, 'permit_cost': 100, 'tax_rate': 0.08},
            'owens_cross_roads': {'labor_rate': 90, 'permit_cost': 200, 'tax_rate': 0.095},
            'birmingham': {'labor_rate': 82, 'permit_cost': 175, 'tax_rate': 0.10},
            'montgomery': {'labor_rate': 80, 'permit_cost': 160, 'tax_rate': 0.095},
            'mobile': {'labor_rate': 78, 'permit_cost': 140, 'tax_rate': 0.09}
        }
    
    def analyze_hvac_quote_request(self, property_data, system_data, preferences):
        """Generate comprehensive AI-powered HVAC quote analysis"""
        try:
            # Extract location-specific pricing
            location_key = property_data.get('city', 'huntsville').lower().replace(' ', '_')
            location_factors = self.alabama_regions.get(location_key, self.alabama_regions['huntsville'])
            
            prompt = f"""
            You are an expert HVAC technician with 25+ years of experience in Alabama's climate. 
            Analyze this quote request for the Huntsville/North Alabama area.
            
            PROPERTY INFORMATION:
            - Address: {property_data.get('address', 'Not provided')}
            - City: {property_data.get('city', 'Huntsville')}
            - Square Footage: {property_data.get('square_footage', 'Not provided')}
            - Year Built: {property_data.get('year_built', 'Not provided')}
            - Stories: {property_data.get('stories', '1')}
            - Home Type: {property_data.get('home_type', 'Single Family')}
            - Ceiling Height: {property_data.get('ceiling_height', '8 feet')}
            - Insulation Quality: {property_data.get('insulation', 'Average')}
            - Windows: {property_data.get('windows', 'Standard')}
            - Ductwork Condition: {property_data.get('ductwork', 'Unknown')}
            
            CURRENT HVAC SYSTEM:
            - System Type: {system_data.get('current_system_type', 'Unknown')}
            - Age: {system_data.get('system_age', 'Unknown')}
            - Brand: {system_data.get('brand', 'Unknown')}
            - Issues/Problems: {system_data.get('issues', 'None specified')}
            - Service Type Needed: {system_data.get('service_type', 'Not specified')}
            - Last Service Date: {system_data.get('last_service', 'Unknown')}
            - Efficiency Rating: {system_data.get('efficiency', 'Unknown')}
            
            CUSTOMER PREFERENCES:
            - Budget Range: {preferences.get('budget_range', 'Not specified')}
            - Timeline: {preferences.get('timeline', 'Flexible')}
            - Energy Efficiency Priority: {preferences.get('energy_efficiency', 'Medium')}
            - Financing Interest: {preferences.get('financing', 'Maybe')}
            - Brand Preference: {preferences.get('brand_preference', 'No preference')}
            - Special Requirements: {preferences.get('special_requirements', 'None')}
            
            LOCATION FACTORS (North Alabama):
            - Climate: Hot, humid summers (90-100°F), mild winters (30-50°F)
            - Average Cooling Days: 120+ days/year
            - Average Heating Days: 60-80 days/year
            - Labor Rate: ${location_factors['labor_rate']}/hour
            - Permit Cost: ${location_factors['permit_cost']}
            
            Provide a comprehensive analysis in JSON format with these exact fields:
            {{
                "system_recommendation": {{
                    "primary_system": "Recommended system type (Heat Pump, Gas Furnace + AC, etc.)",
                    "size_tons": "Recommended tonnage (1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0)",
                    "efficiency_rating": "SEER/HSPF ratings",
                    "brand_recommendations": ["Top 3 recommended brands"],
                    "justification": "Why this system is recommended"
                }},
                "pricing_breakdown": {{
                    "equipment_cost_low": "Conservative equipment estimate",
                    "equipment_cost_high": "Premium equipment estimate", 
                    "labor_cost": "Installation labor estimate",
                    "permits_fees": "Permits and inspection fees",
                    "additional_costs": "Ductwork, electrical, etc.",
                    "total_estimate_low": "Total conservative estimate",
                    "total_estimate_high": "Total premium estimate"
                }},
                "energy_analysis": {{
                    "annual_cooling_cost": "Estimated summer cooling costs",
                    "annual_heating_cost": "Estimated winter heating costs",
                    "potential_savings": "Savings vs current system",
                    "payback_period": "Years to recoup investment",
                    "carbon_footprint": "Environmental impact assessment"
                }},
                "installation_details": {{
                    "timeline": "Estimated installation timeframe",
                    "complexity_factors": ["Factors affecting installation"],
                    "site_requirements": "Preparation needed",
                    "permits_required": ["List of required permits"],
                    "seasonal_considerations": "Best time to install"
                }},
                "maintenance_plan": {{
                    "recommended_schedule": "Maintenance frequency",
                    "annual_cost": "Estimated maintenance costs",
                    "warranty_info": "Warranty coverage details",
                    "filter_schedule": "Filter replacement frequency",
                    "key_maintenance_items": ["Critical maintenance tasks"]
                }},
                "rebates_incentives": {{
                    "utility_rebates": "Available utility company rebates",
                    "manufacturer_rebates": "Equipment manufacturer incentives",
                    "tax_credits": "Federal/state tax credit eligibility",
                    "total_potential_savings": "Maximum rebate/credit amount"
                }},
                "urgency_assessment": {{
                    "priority_score": "1-10 urgency rating",
                    "risk_factors": ["Risks of delaying replacement"],
                    "recommended_timeline": "When work should be completed",
                    "emergency_indicators": ["Signs requiring immediate attention"]
                }},
                "additional_recommendations": {{
                    "indoor_air_quality": "IAQ improvement suggestions",
                    "smart_thermostat": "Thermostat upgrade recommendations",
                    "ductwork_assessment": "Duct evaluation needs",
                    "insulation_upgrades": "Insulation improvement opportunities",
                    "ventilation_improvements": "Fresh air ventilation options"
                }}
            }}
            """
            
            response = groq_client.chat.completions.create(
                model="llama-3.1-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert HVAC technician and energy consultant specializing in Alabama climate conditions. Provide accurate, location-specific recommendations with detailed cost analysis. Always respond with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.2,
                max_tokens=2000
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Add location-specific adjustments
            result['location_factors'] = location_factors
            result['service_area'] = property_data.get('city', 'Huntsville')
            
            return result
            
        except Exception as e:
            logging.error(f"Error analyzing HVAC quote request: {e}")
            return self._generate_fallback_quote(property_data, system_data, preferences)
    
    def analyze_subcontractor_routing(self, location, service_type, urgency_level):
        """Determine if service should be handled locally or routed to partner"""
        try:
            prompt = f"""
            Analyze this HVAC service request for routing decisions:
            
            SERVICE DETAILS:
            - Location: {location}
            - Service Type: {service_type}
            - Urgency Level: {urgency_level}
            
            PRIMARY SERVICE AREA (handle locally):
            - Huntsville, AL
            - Madison, AL
            - Decatur, AL
            - Athens, AL
            - Owens Cross Roads, AL
            - Within 30 miles of Huntsville
            
            Provide routing analysis in JSON format:
            {{
                "route_locally": "true/false - should we handle this locally?",
                "distance_from_base": "estimated miles from Huntsville",
                "recommended_action": "handle_locally, route_to_partner, or refer_out",
                "partner_criteria": {{
                    "required_certifications": ["Required contractor certifications"],
                    "minimum_rating": "Minimum customer rating required",
                    "response_time": "Required response timeframe",
                    "specialization": "Required expertise level"
                }},
                "local_capacity": {{
                    "can_handle": "true/false - do we have capacity?",
                    "estimated_schedule": "when we could service",
                    "crew_requirements": "crew size and skills needed"
                }},
                "quality_assurance": {{
                    "follow_up_required": "true/false",
                    "quality_check_timeline": "when to check on work",
                    "customer_satisfaction_tracking": "how to monitor results"
                }}
            }}
            """
            
            response = groq_client.chat.completions.create(
                model="llama-3.1-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a service dispatch coordinator for an HVAC company based in Huntsville, AL. Help determine optimal service routing and partner selection."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logging.error(f"Error analyzing subcontractor routing: {e}")
            return {
                'route_locally': True,
                'distance_from_base': 'Unknown',
                'recommended_action': 'handle_locally',
                'error': str(e)
            }
    
    def generate_seasonal_pricing_adjustments(self, quote_data, current_season):
        """Apply seasonal pricing and scheduling adjustments"""
        try:
            prompt = f"""
            Adjust HVAC pricing and scheduling based on seasonal factors:
            
            CURRENT SEASON: {current_season}
            BASE QUOTE: {json.dumps(quote_data)}
            
            SEASONAL CONSIDERATIONS:
            - Spring (Mar-May): High demand for AC prep, moderate pricing
            - Summer (Jun-Aug): Peak AC demand, premium pricing, extended lead times
            - Fall (Sep-Nov): Heating prep, moderate demand, good availability
            - Winter (Dec-Feb): Low demand, best pricing, quick availability
            
            ALABAMA SPECIFIC FACTORS:
            - Hurricane season impacts (Jun-Nov)
            - Peak cooling season (May-Sep)
            - Minimal heating season (Dec-Feb)
            - Equipment availability fluctuations
            
            Provide seasonal adjustments in JSON format:
            {{
                "pricing_adjustments": {{
                    "seasonal_multiplier": "percentage adjustment (+/- %)",
                    "demand_factor": "high/medium/low current demand",
                    "availability_impact": "equipment availability status"
                }},
                "scheduling_impact": {{
                    "lead_time": "current lead time for installation",
                    "rush_job_availability": "can we expedite if needed?",
                    "best_install_window": "optimal timing recommendation"
                }},
                "seasonal_recommendations": {{
                    "timing_advice": "best time to schedule installation",
                    "cost_savings_opportunity": "potential savings by timing",
                    "weather_considerations": "weather-related factors"
                }},
                "adjusted_quote": {{
                    "new_total_low": "seasonally adjusted low estimate",
                    "new_total_high": "seasonally adjusted high estimate",
                    "savings_opportunity": "potential savings with different timing"
                }}
            }}
            """
            
            response = groq_client.chat.completions.create(
                model="llama-3.1-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an HVAC business analyst specializing in seasonal market dynamics and pricing optimization for the Alabama market."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.2,
                max_tokens=800
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logging.error(f"Error generating seasonal adjustments: {e}")
            return {'error': str(e)}
    
    def analyze_customer_communication_style(self, customer_data, interaction_history):
        """Analyze optimal communication approach for customer"""
        try:
            prompt = f"""
            Analyze this customer's communication preferences and suggest optimal approach:
            
            CUSTOMER DATA:
            - Name: {customer_data.get('name', 'Unknown')}
            - Age Range: {customer_data.get('age_range', 'Unknown')}
            - Communication History: {interaction_history}
            - Preferred Contact: {customer_data.get('preferred_contact', 'Unknown')}
            - Technical Knowledge: {customer_data.get('technical_level', 'Unknown')}
            
            Provide communication strategy in JSON format:
            {{
                "communication_style": {{
                    "technical_level": "basic/intermediate/advanced explanations needed",
                    "preferred_channel": "phone/email/text/in-person preference",
                    "response_timing": "immediate/same-day/flexible response expectations",
                    "decision_making_style": "quick/deliberate/research-heavy approach"
                }},
                "messaging_approach": {{
                    "key_motivators": ["what drives their decisions"],
                    "concerns_to_address": ["likely worries or objections"],
                    "value_propositions": ["most compelling benefits to highlight"],
                    "communication_tone": "formal/casual/technical recommended tone"
                }},
                "follow_up_strategy": {{
                    "frequency": "how often to follow up",
                    "content_focus": "what to emphasize in follow-ups",
                    "decision_timeline": "expected decision timeframe"
                }}
            }}
            """
            
            response = groq_client.chat.completions.create(
                model="llama-3.1-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a customer communication specialist for HVAC services. Help optimize customer interactions for better conversion and satisfaction."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=800
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logging.error(f"Error analyzing customer communication: {e}")
            return {'error': str(e)}
    
    def _generate_fallback_quote(self, property_data, system_data, preferences):
        """Generate a basic fallback quote when AI analysis fails"""
        sq_ft = property_data.get('square_footage', 2000)
        if isinstance(sq_ft, str):
            try:
                sq_ft = int(sq_ft.replace(',', ''))
            except:
                sq_ft = 2000
        
        # Basic tonnage calculation: 400-600 sq ft per ton
        tonnage = max(1.5, min(5.0, sq_ft / 500))
        base_cost = tonnage * 3000  # $3000 per ton base cost
        
        return {
            'system_recommendation': {
                'primary_system': 'Heat Pump System',
                'size_tons': f'{tonnage:.1f}',
                'efficiency_rating': '16 SEER / 9.5 HSPF',
                'brand_recommendations': ['Carrier', 'Trane', 'Lennox'],
                'justification': 'Standard recommendation for Alabama climate'
            },
            'pricing_breakdown': {
                'equipment_cost_low': f'${base_cost:,.0f}',
                'equipment_cost_high': f'${base_cost * 1.5:,.0f}',
                'labor_cost': f'${base_cost * 0.4:,.0f}',
                'permits_fees': '$150',
                'total_estimate_low': f'${base_cost * 1.5:,.0f}',
                'total_estimate_high': f'${base_cost * 2.1:,.0f}'
            },
            'urgency_assessment': {
                'priority_score': 5,
                'recommended_timeline': 'Contact for detailed assessment',
                'risk_factors': ['Manual assessment required']
            },
            'ai_analysis_note': 'Basic estimate provided - detailed AI analysis unavailable'
        }

# Initialize the HVAC AI service
hvac_ai_service = HVACAIService()