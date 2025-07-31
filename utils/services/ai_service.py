
import json
import os
import logging
from groq import Groq
from datetime import datetime, timedelta
import asyncio
from typing import Dict, List, Optional

# Using Groq for fast AI inference
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
groq_client = Groq(api_key=GROQ_API_KEY)

class EnhancedAIService:
    """Next-generation AI service with advanced business intelligence and predictive analytics"""
    
    def __init__(self):
        self.models = {
            'analysis': 'llama-3.1-70b-versatile',      # Best for complex analysis
            'creative': 'llama-3.1-8b-instant',         # Fast for creative tasks
            'coding': 'llama-3.1-70b-versatile',        # Best for code generation
            'conversation': 'llama-3.1-8b-instant'      # Fast for chat
        }
        self.conversation_history = []
    
    def analyze_business_intelligence(self, business_data, market_data=None):
        """Advanced business intelligence analysis with predictive insights"""
        try:
            prompt = f"""
            You are a senior business intelligence analyst with 20+ years of experience in construction and service industries.
            Analyze this comprehensive business data and provide strategic insights:
            
            BUSINESS DATA:
            {json.dumps(business_data, indent=2)}
            
            MARKET CONTEXT:
            {json.dumps(market_data or {}, indent=2)}
            
            Provide a comprehensive analysis in JSON format:
            {{
                "executive_summary": {{
                    "business_health_score": "1-100 overall health rating",
                    "key_strengths": ["Top 3 business strengths"],
                    "critical_risks": ["Top 3 risks requiring attention"],
                    "growth_trajectory": "declining/stable/growing/accelerating",
                    "competitive_position": "market leader/strong/average/developing",
                    "strategic_priority": "Primary focus area for next 90 days"
                }},
                "financial_intelligence": {{
                    "revenue_optimization": {{
                        "current_efficiency": "percentage of potential being realized",
                        "untapped_revenue": "estimated monthly revenue opportunity",
                        "pricing_strategy": "underpriced/optimal/overpriced analysis",
                        "cash_flow_prediction": "next 3 months cash flow forecast"
                    }},
                    "cost_optimization": {{
                        "efficiency_score": "operational efficiency rating 1-10",
                        "cost_reduction_opportunities": ["specific cost-saving strategies"],
                        "roi_improvement_areas": ["highest ROI improvement opportunities"]
                    }}
                }},
                "customer_intelligence": {{
                    "satisfaction_indicators": {{
                        "loyalty_score": "customer loyalty assessment 1-10",
                        "retention_risk": "percentage at risk of churning",
                        "upsell_opportunities": "revenue potential from existing customers"
                    }},
                    "acquisition_strategy": {{
                        "ideal_customer_profile": "description of highest-value prospects",
                        "conversion_optimization": "specific steps to improve lead conversion",
                        "referral_potential": "estimated referral program impact"
                    }}
                }},
                "operational_intelligence": {{
                    "productivity_analysis": {{
                        "crew_utilization": "current workforce efficiency percentage",
                        "bottleneck_identification": ["primary operational constraints"],
                        "capacity_optimization": "recommended capacity adjustments"
                    }},
                    "quality_indicators": {{
                        "service_quality_score": "overall service quality 1-10",
                        "improvement_priorities": ["top quality improvement areas"],
                        "customer_satisfaction_drivers": ["key factors affecting satisfaction"]
                    }}
                }},
                "predictive_insights": {{
                    "next_month_forecast": {{
                        "revenue_prediction": "predicted revenue with confidence level",
                        "customer_growth": "predicted new customer acquisition",
                        "operational_challenges": ["anticipated challenges"]
                    }},
                    "seasonal_planning": {{
                        "peak_season_preparation": "recommendations for high-demand periods",
                        "off_season_strategy": "revenue diversification strategies",
                        "resource_planning": "staffing and resource recommendations"
                    }}
                }},
                "strategic_recommendations": {{
                    "immediate_actions": ["actions to take within 7 days"],
                    "short_term_goals": ["objectives for next 30 days"],
                    "medium_term_strategy": ["strategic initiatives for next 90 days"],
                    "long_term_vision": ["growth strategies for next 12 months"]
                }},
                "competitive_analysis": {{
                    "market_position": "detailed market position assessment",
                    "differentiation_opportunities": ["ways to stand out from competitors"],
                    "market_share_potential": "realistic market share growth opportunities"
                }},
                "risk_assessment": {{
                    "business_risks": ["identified business risks with severity"],
                    "mitigation_strategies": ["specific risk mitigation approaches"],
                    "contingency_planning": "recommended contingency measures"
                }}
            }}
            """
            
            response = groq_client.chat.completions.create(
                model=self.models['analysis'],
                messages=[
                    {
                        "role": "system",
                        "content": "You are an elite business intelligence analyst with expertise in construction, HVAC, and service industries. Provide data-driven insights with specific, actionable recommendations. Always respond with valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=3000
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logging.error(f"Enhanced business intelligence analysis failed: {e}")
            return {"error": f"Analysis failed: {str(e)}"}
    
    def generate_strategic_recommendations(self, business_context, goals):
        """Generate comprehensive strategic recommendations"""
        try:
            prompt = f"""
            As a strategic business consultant, analyze this business context and goals to provide actionable recommendations:
            
            BUSINESS CONTEXT:
            {json.dumps(business_context, indent=2)}
            
            BUSINESS GOALS:
            {json.dumps(goals, indent=2)}
            
            Provide strategic recommendations in JSON format:
            {{
                "growth_strategy": {{
                    "revenue_growth_plan": {{
                        "target_increase": "realistic monthly revenue growth percentage",
                        "growth_channels": ["specific revenue growth strategies"],
                        "investment_required": "estimated investment needed",
                        "timeline": "expected timeframe for results"
                    }},
                    "market_expansion": {{
                        "new_markets": ["potential new market opportunities"],
                        "service_expansion": ["new services to consider"],
                        "geographic_expansion": "territorial growth recommendations"
                    }}
                }},
                "operational_excellence": {{
                    "efficiency_improvements": ["specific operational optimizations"],
                    "technology_upgrades": ["recommended technology investments"],
                    "process_optimization": ["workflow improvements"],
                    "quality_enhancements": ["service quality improvements"]
                }},
                "financial_optimization": {{
                    "cash_flow_improvement": ["cash flow optimization strategies"],
                    "cost_reduction": ["cost-cutting opportunities without quality loss"],
                    "pricing_strategy": "optimal pricing approach",
                    "investment_priorities": ["highest ROI investment opportunities"]
                }},
                "customer_experience": {{
                    "satisfaction_improvements": ["specific customer experience enhancements"],
                    "retention_strategies": ["customer loyalty building approaches"],
                    "communication_optimization": ["customer communication improvements"],
                    "service_differentiation": ["unique value propositions to develop"]
                }},
                "competitive_advantage": {{
                    "unique_positioning": "recommended market positioning",
                    "differentiation_strategy": "how to stand out from competitors",
                    "innovation_opportunities": ["areas for service innovation"],
                    "brand_strengthening": ["brand building recommendations"]
                }},
                "implementation_roadmap": {{
                    "phase_1_priorities": ["immediate actions (0-30 days)"],
                    "phase_2_initiatives": ["short-term projects (30-90 days)"],
                    "phase_3_strategy": ["medium-term goals (90-180 days)"],
                    "success_metrics": ["key performance indicators to track"]
                }}
            }}
            """
            
            response = groq_client.chat.completions.create(
                model=self.models['analysis'],
                messages=[
                    {
                        "role": "system",
                        "content": "You are a senior strategic business consultant specializing in service businesses. Provide specific, actionable recommendations with clear implementation steps. Always respond with valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=2500
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logging.error(f"Strategic recommendations generation failed: {e}")
            return {"error": f"Strategy generation failed: {str(e)}"}
    
    def analyze_market_opportunities(self, location, industry_data=None):
        """Analyze market opportunities and competitive landscape"""
        try:
            prompt = f"""
            Analyze market opportunities for a construction/HVAC business in this location:
            
            LOCATION: {location}
            INDUSTRY DATA: {json.dumps(industry_data or {}, indent=2)}
            
            Provide market analysis in JSON format:
            {{
                "market_overview": {{
                    "market_size": "estimated total addressable market",
                    "growth_rate": "annual market growth percentage",
                    "seasonal_patterns": "seasonal demand patterns",
                    "economic_factors": ["key economic drivers affecting demand"]
                }},
                "competitive_landscape": {{
                    "competition_level": "low/moderate/high competition assessment",
                    "key_competitors": ["major competitors in the area"],
                    "market_gaps": ["underserved market segments"],
                    "differentiation_opportunities": ["ways to stand out"]
                }},
                "customer_segments": {{
                    "primary_targets": ["most valuable customer segments"],
                    "emerging_segments": ["growing customer segments"],
                    "customer_pain_points": ["common customer challenges"],
                    "willingness_to_pay": "price sensitivity analysis"
                }},
                "opportunity_assessment": {{
                    "high_potential_services": ["services with highest demand"],
                    "emerging_trends": ["industry trends creating opportunities"],
                    "technology_opportunities": ["tech-enabled service opportunities"],
                    "partnership_opportunities": ["potential strategic partnerships"]
                }},
                "market_entry_strategy": {{
                    "positioning_recommendation": "optimal market positioning",
                    "pricing_strategy": "competitive pricing approach",
                    "marketing_channels": ["most effective marketing approaches"],
                    "timeline_to_market": "realistic market penetration timeline"
                }},
                "risk_factors": {{
                    "market_risks": ["potential market challenges"],
                    "competitive_threats": ["key competitive risks"],
                    "economic_risks": ["economic factors that could impact business"],
                    "mitigation_strategies": ["risk mitigation approaches"]
                }}
            }}
            """
            
            response = groq_client.chat.completions.create(
                model=self.models['analysis'],
                messages=[
                    {
                        "role": "system",
                        "content": "You are a market research analyst specializing in construction and HVAC industries. Provide comprehensive market insights with actionable recommendations. Always respond with valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=2000
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logging.error(f"Market opportunity analysis failed: {e}")
            return {"error": f"Market analysis failed: {str(e)}"}
    
    def generate_customer_insights(self, customer_data, interaction_history):
        """Generate deep customer insights and personalization recommendations"""
        try:
            prompt = f"""
            Analyze this customer data to provide deep insights and personalization recommendations:
            
            CUSTOMER DATA:
            {json.dumps(customer_data, indent=2)}
            
            INTERACTION HISTORY:
            {json.dumps(interaction_history, indent=2)}
            
            Provide customer insights in JSON format:
            {{
                "customer_profile": {{
                    "personality_type": "analytical/relationship/driver/expressive assessment",
                    "communication_style": "preferred communication approach",
                    "decision_making_pattern": "how they make purchasing decisions",
                    "value_drivers": ["what motivates their purchasing decisions"]
                }},
                "behavioral_insights": {{
                    "engagement_patterns": "how they prefer to interact",
                    "service_preferences": ["preferred service approaches"],
                    "timing_preferences": "optimal contact timing",
                    "channel_preferences": ["preferred communication channels"]
                }},
                "lifetime_value_assessment": {{
                    "clv_prediction": "estimated customer lifetime value",
                    "growth_potential": "potential for increased business",
                    "referral_likelihood": "probability of referring others",
                    "retention_risk": "risk of customer churn"
                }},
                "personalization_strategy": {{
                    "communication_approach": "personalized communication strategy",
                    "service_recommendations": ["services most likely to interest them"],
                    "pricing_strategy": "optimal pricing approach for this customer",
                    "relationship_building": ["specific relationship building tactics"]
                }},
                "upsell_opportunities": {{
                    "immediate_opportunities": ["services they might need soon"],
                    "seasonal_opportunities": ["seasonal service recommendations"],
                    "long_term_potential": ["future service needs"],
                    "bundling_opportunities": ["services that could be bundled"]
                }},
                "retention_strategy": {{
                    "satisfaction_drivers": ["key factors for their satisfaction"],
                    "loyalty_building": ["specific loyalty building approaches"],
                    "proactive_service": ["proactive services to offer"],
                    "communication_frequency": "optimal follow-up frequency"
                }}
            }}
            """
            
            response = groq_client.chat.completions.create(
                model=self.models['analysis'],
                messages=[
                    {
                        "role": "system",
                        "content": "You are a customer behavior analyst with expertise in service industries. Provide deep customer insights with specific personalization recommendations. Always respond with valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=2000
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logging.error(f"Customer insights analysis failed: {e}")
            return {"error": f"Customer analysis failed: {str(e)}"}
    
    def generate_operational_recommendations(self, operational_data, performance_metrics):
        """Generate operational optimization recommendations"""
        try:
            prompt = f"""
            Analyze operational data and performance metrics to provide optimization recommendations:
            
            OPERATIONAL DATA:
            {json.dumps(operational_data, indent=2)}
            
            PERFORMANCE METRICS:
            {json.dumps(performance_metrics, indent=2)}
            
            Provide operational recommendations in JSON format:
            {{
                "workflow_optimization": {{
                    "process_improvements": ["specific workflow enhancements"],
                    "bottleneck_solutions": ["solutions for identified bottlenecks"],
                    "automation_opportunities": ["processes that could be automated"],
                    "efficiency_gains": "estimated efficiency improvement percentage"
                }},
                "resource_optimization": {{
                    "staffing_recommendations": "optimal staffing strategy",
                    "equipment_utilization": ["equipment optimization opportunities"],
                    "scheduling_improvements": ["scheduling optimization strategies"],
                    "capacity_planning": "recommended capacity adjustments"
                }},
                "quality_improvements": {{
                    "quality_control_enhancements": ["quality improvement strategies"],
                    "customer_satisfaction_drivers": ["key satisfaction improvement areas"],
                    "error_reduction": ["strategies to reduce errors/rework"],
                    "service_standardization": ["standardization opportunities"]
                }},
                "cost_optimization": {{
                    "cost_reduction_opportunities": ["specific cost-saving strategies"],
                    "waste_elimination": ["waste reduction opportunities"],
                    "supplier_optimization": ["supplier relationship improvements"],
                    "overhead_reduction": ["overhead cost optimization"]
                }},
                "technology_recommendations": {{
                    "software_solutions": ["recommended software implementations"],
                    "hardware_upgrades": ["equipment upgrade recommendations"],
                    "integration_opportunities": ["system integration possibilities"],
                    "roi_analysis": "expected return on technology investments"
                }},
                "performance_enhancement": {{
                    "kpi_improvements": ["key performance indicator targets"],
                    "measurement_systems": ["recommended measurement approaches"],
                    "feedback_mechanisms": ["customer/staff feedback improvements"],
                    "continuous_improvement": ["ongoing improvement strategies"]
                }}
            }}
            """
            
            response = groq_client.chat.completions.create(
                model=self.models['analysis'],
                messages=[
                    {
                        "role": "system",
                        "content": "You are an operational excellence consultant specializing in service businesses. Provide specific, actionable operational improvements with measurable outcomes. Always respond with valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=2000
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logging.error(f"Operational recommendations generation failed: {e}")
            return {"error": f"Operational analysis failed: {str(e)}"}
    
    def chat_with_context(self, message, context=None, conversation_id=None):
        """Enhanced conversational AI with context awareness"""
        try:
            # Build conversation context
            context_prompt = ""
            if context:
                context_prompt = f"\nCONTEXT: {json.dumps(context, indent=2)}\n"
            
            # Add conversation history
            messages = [
                {
                    "role": "system",
                    "content": f"""You are an advanced AI business assistant specializing in construction, HVAC, and service businesses. 
                    You have access to comprehensive business data and can provide intelligent insights, recommendations, and assistance.
                    
                    Your capabilities include:
                    - Business intelligence analysis
                    - Strategic planning assistance
                    - Operational optimization
                    - Customer relationship guidance
                    - Financial analysis
                    - Market insights
                    
                    Always provide helpful, accurate, and actionable responses.{context_prompt}"""
                }
            ]
            
            # Add recent conversation history if available
            if hasattr(self, 'conversation_history') and self.conversation_history:
                messages.extend(self.conversation_history[-6:])  # Last 6 messages for context
            
            messages.append({"role": "user", "content": message})
            
            response = groq_client.chat.completions.create(
                model=self.models['conversation'],
                messages=messages,
                temperature=0.3,
                max_tokens=1500
            )
            
            ai_response = response.choices[0].message.content
            
            # Update conversation history
            if not hasattr(self, 'conversation_history'):
                self.conversation_history = []
            
            self.conversation_history.append({"role": "user", "content": message})
            self.conversation_history.append({"role": "assistant", "content": ai_response})
            
            # Keep only last 10 exchanges
            if len(self.conversation_history) > 20:
                self.conversation_history = self.conversation_history[-20:]
            
            return {
                "response": ai_response,
                "conversation_id": conversation_id or "default",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logging.error(f"Chat with context failed: {e}")
            return {"error": f"Chat failed: {str(e)}"}
    
    def analyze_predictive_trends(self, historical_data, external_factors=None):
        """Advanced predictive analytics for business trends"""
        try:
            prompt = f"""
            Analyze historical business data to predict future trends and opportunities:
            
            HISTORICAL DATA:
            {json.dumps(historical_data, indent=2)}
            
            EXTERNAL FACTORS:
            {json.dumps(external_factors or {}, indent=2)}
            
            Provide predictive analysis in JSON format:
            {{
                "trend_analysis": {{
                    "revenue_trend": "upward/stable/declining revenue trajectory",
                    "customer_growth_trend": "customer acquisition pattern analysis",
                    "seasonal_patterns": ["identified seasonal business patterns"],
                    "cycle_predictions": "business cycle predictions"
                }},
                "demand_forecasting": {{
                    "next_month_demand": "predicted demand level for next month",
                    "quarterly_forecast": "3-month demand prediction",
                    "peak_periods": ["predicted high-demand periods"],
                    "low_periods": ["predicted low-demand periods"]
                }},
                "market_predictions": {{
                    "market_growth_forecast": "predicted market growth rate",
                    "competitive_landscape_changes": ["expected competitive changes"],
                    "technology_impact": "predicted technology disruptions",
                    "regulatory_changes": ["potential regulatory impacts"]
                }},
                "opportunity_predictions": {{
                    "emerging_opportunities": ["predicted new opportunities"],
                    "service_demand_shifts": ["predicted service demand changes"],
                    "customer_behavior_trends": ["predicted customer behavior changes"],
                    "pricing_opportunities": ["predicted pricing optimization opportunities"]
                }},
                "risk_predictions": {{
                    "business_risks": ["predicted business risks"],
                    "market_risks": ["predicted market challenges"],
                    "competitive_threats": ["predicted competitive threats"],
                    "mitigation_strategies": ["recommended risk mitigation approaches"]
                }},
                "strategic_recommendations": {{
                    "preparation_strategies": ["strategies to prepare for predicted trends"],
                    "investment_timing": "optimal timing for business investments",
                    "resource_planning": "recommended resource allocation",
                    "market_positioning": "optimal positioning for predicted market conditions"
                }}
            }}
            """
            
            response = groq_client.chat.completions.create(
                model=self.models['analysis'],
                messages=[
                    {
                        "role": "system",
                        "content": "You are a predictive analytics expert specializing in business forecasting. Provide data-driven predictions with confidence levels and actionable recommendations. Always respond with valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=2500
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logging.error(f"Predictive trends analysis failed: {e}")
            return {"error": f"Predictive analysis failed: {str(e)}"}
    
    # Legacy methods for backward compatibility
    def analyze_contact_message(self, message):
        """Legacy method - redirects to enhanced analysis"""
        try:
            message_data = {
                'name': getattr(message, 'name', 'Unknown'),
                'email': getattr(message, 'email', ''),
                'phone': getattr(message, 'phone', ''),
                'subject': getattr(message, 'subject', ''),
                'message': getattr(message, 'message', '')
            }
            
            return self.generate_customer_insights(message_data, [])
            
        except Exception as e:
            return {"error": f"Legacy analysis failed: {str(e)}"}
    
    def generate_service_recommendations(self, service_request):
        """Legacy method - enhanced service recommendations"""
        try:
            request_data = {
                'service': getattr(service_request, 'service', ''),
                'location': getattr(service_request, 'location', ''),
                'description': getattr(service_request, 'description', ''),
                'budget_range': getattr(service_request, 'budget_range', '')
            }
            
            return self.analyze_market_opportunities(request_data['location'], request_data)
            
        except Exception as e:
            return {"error": f"Service recommendations failed: {str(e)}"}

# Initialize the enhanced AI service
ai_service = EnhancedAIService()
