
import json
import os
import logging
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from groq import Groq
from typing import Dict, List, Optional, Any

# Initialize Groq client
groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

class AdvancedAIAnalytics:
    """Advanced AI-powered analytics and machine learning for business optimization"""
    
    def __init__(self):
        self.model = 'llama-3.1-70b-versatile'
        self.analysis_cache = {}
    
    def comprehensive_business_analysis(self, storage):
        """Perform comprehensive AI-powered business analysis"""
        try:
            # Gather all business data
            contacts = storage.get_all_contacts()
            quotes = storage.get_all_quotes()
            invoices = storage.get_all_invoices()
            jobs = storage.get_all_jobs()
            
            business_data = {
                'total_contacts': len(contacts),
                'total_quotes': len(quotes),
                'total_invoices': len(invoices),
                'total_jobs': len(jobs),
                'revenue_streams': self._analyze_revenue_streams(invoices),
                'customer_patterns': self._analyze_customer_patterns(contacts, quotes, invoices),
                'operational_metrics': self._calculate_operational_metrics(jobs, quotes),
                'financial_health': self._assess_financial_health(invoices, quotes)
            }
            
            prompt = f"""
            Perform a comprehensive AI analysis of this business data for a construction/HVAC company:
            
            BUSINESS DATA:
            {json.dumps(business_data, indent=2)}
            
            Provide a detailed analysis in JSON format:
            {{
                "executive_dashboard": {{
                    "overall_health_score": "1-100 business health rating",
                    "performance_grade": "A/B/C/D/F performance grade",
                    "key_achievements": ["top 3 business achievements"],
                    "critical_issues": ["top 3 issues requiring immediate attention"],
                    "strategic_focus": "primary strategic focus area"
                }},
                "ai_insights": {{
                    "hidden_patterns": ["patterns discovered in the data"],
                    "correlation_discoveries": ["unexpected correlations found"],
                    "anomaly_detection": ["unusual patterns or outliers"],
                    "predictive_indicators": ["leading indicators for business performance"]
                }},
                "optimization_opportunities": {{
                    "revenue_optimization": {{
                        "quick_wins": ["immediate revenue improvement opportunities"],
                        "medium_term": ["30-90 day revenue strategies"],
                        "long_term": ["strategic revenue initiatives"],
                        "estimated_impact": "total potential revenue increase"
                    }},
                    "cost_optimization": {{
                        "immediate_savings": ["cost reduction opportunities"],
                        "efficiency_improvements": ["operational efficiency gains"],
                        "waste_elimination": ["identified waste areas"],
                        "estimated_savings": "total potential cost savings"
                    }}
                }},
                "customer_intelligence": {{
                    "segment_analysis": {{
                        "high_value_segments": ["most valuable customer segments"],
                        "growth_segments": ["fastest growing customer segments"],
                        "at_risk_segments": ["customer segments at risk of churn"],
                        "opportunity_segments": ["underserved market segments"]
                    }},
                    "behavioral_insights": {{
                        "purchase_patterns": ["customer purchase behavior patterns"],
                        "communication_preferences": ["optimal customer communication strategies"],
                        "satisfaction_drivers": ["key factors driving customer satisfaction"],
                        "loyalty_factors": ["factors that increase customer loyalty"]
                    }}
                }},
                "operational_intelligence": {{
                    "efficiency_analysis": {{
                        "productivity_score": "operational productivity rating 1-10",
                        "bottleneck_identification": ["operational bottlenecks"],
                        "resource_utilization": "resource utilization assessment",
                        "quality_indicators": ["service quality performance indicators"]
                    }},
                    "process_optimization": {{
                        "workflow_improvements": ["recommended workflow enhancements"],
                        "automation_opportunities": ["processes suitable for automation"],
                        "standardization_needs": ["areas requiring standardization"],
                        "technology_gaps": ["technology upgrade opportunities"]
                    }}
                }},
                "predictive_analytics": {{
                    "growth_forecast": {{
                        "next_quarter_prediction": "predicted performance next quarter",
                        "annual_projection": "full year business projection",
                        "scenario_analysis": ["best/worst/most likely scenarios"],
                        "confidence_levels": "prediction confidence assessment"
                    }},
                    "risk_assessment": {{
                        "business_risks": ["identified business risks with probability"],
                        "market_risks": ["external market risks"],
                        "operational_risks": ["internal operational risks"],
                        "mitigation_strategies": ["recommended risk mitigation approaches"]
                    }}
                }},
                "strategic_recommendations": {{
                    "immediate_actions": ["actions to take within 7 days"],
                    "monthly_objectives": ["goals for next 30 days"],
                    "quarterly_strategy": ["strategic initiatives for next 90 days"],
                    "annual_vision": ["long-term strategic vision"],
                    "success_metrics": ["KPIs to track progress"]
                }},
                "competitive_positioning": {{
                    "market_position": "current market position assessment",
                    "competitive_advantages": ["unique competitive advantages"],
                    "improvement_areas": ["areas for competitive improvement"],
                    "differentiation_strategy": "recommended differentiation approach"
                }}
            }}
            """
            
            response = groq_client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an advanced AI business analyst with expertise in construction and service industries. Provide comprehensive, data-driven insights with specific, actionable recommendations. Always respond with valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=4000
            )
            
            analysis = json.loads(response.choices[0].message.content)
            analysis['analysis_timestamp'] = datetime.now().isoformat()
            analysis['data_confidence'] = self._calculate_data_confidence(business_data)
            
            return analysis
            
        except Exception as e:
            logging.error(f"Comprehensive business analysis failed: {e}")
            return {"error": f"Analysis failed: {str(e)}"}
    
    def _analyze_revenue_streams(self, invoices):
        """Analyze revenue stream patterns"""
        revenue_data = {
            'total_revenue': sum([inv.total_amount for inv in invoices if inv.total_amount]),
            'average_invoice': sum([inv.total_amount for inv in invoices if inv.total_amount]) / len(invoices) if invoices else 0,
            'revenue_by_service': {},
            'monthly_revenue': {}
        }
        
        for invoice in invoices:
            if hasattr(invoice, 'service_type') and invoice.service_type:
                service = invoice.service_type
                revenue_data['revenue_by_service'][service] = revenue_data['revenue_by_service'].get(service, 0) + (invoice.total_amount or 0)
        
        return revenue_data
    
    def _analyze_customer_patterns(self, contacts, quotes, invoices):
        """Analyze customer behavior patterns"""
        patterns = {
            'total_customers': len(contacts),
            'quote_to_customer_ratio': len(quotes) / len(contacts) if contacts else 0,
            'conversion_patterns': {},
            'customer_lifecycle': {}
        }
        
        # Analyze conversion patterns
        converted_quotes = [q for q in quotes if hasattr(q, 'status') and q.status == 'accepted']
        patterns['conversion_rate'] = len(converted_quotes) / len(quotes) if quotes else 0
        
        return patterns
    
    def _calculate_operational_metrics(self, jobs, quotes):
        """Calculate operational performance metrics"""
        metrics = {
            'total_jobs': len(jobs),
            'jobs_per_quote': len(jobs) / len(quotes) if quotes else 0,
            'completion_patterns': {},
            'efficiency_indicators': {}
        }
        
        # Calculate completion rates
        completed_jobs = [j for j in jobs if hasattr(j, 'status') and j.status == 'completed']
        metrics['completion_rate'] = len(completed_jobs) / len(jobs) if jobs else 0
        
        return metrics
    
    def _assess_financial_health(self, invoices, quotes):
        """Assess financial health indicators"""
        health = {
            'revenue_trend': 'stable',
            'cash_flow_indicators': {},
            'profitability_metrics': {},
            'financial_ratios': {}
        }
        
        # Calculate basic financial health indicators
        total_revenue = sum([inv.total_amount for inv in invoices if inv.total_amount])
        total_quotes = sum([q.total_amount for q in quotes if hasattr(q, 'total_amount') and q.total_amount])
        
        health['quote_to_revenue_ratio'] = total_revenue / total_quotes if total_quotes > 0 else 0
        
        return health
    
    def _calculate_data_confidence(self, business_data):
        """Calculate confidence level based on data availability"""
        data_points = 0
        total_records = 0
        
        for key, value in business_data.items():
            if isinstance(value, (int, float)) and value > 0:
                data_points += 1
                total_records += value
            elif isinstance(value, dict) and value:
                data_points += len(value)
        
        if total_records > 100:
            return "High"
        elif total_records > 50:
            return "Medium"
        elif total_records > 10:
            return "Developing"
        else:
            return "Limited"
    
    def generate_ai_recommendations(self, business_context, industry_benchmarks=None):
        """Generate AI-powered strategic recommendations"""
        try:
            prompt = f"""
            Based on this business context and industry benchmarks, provide strategic AI recommendations:
            
            BUSINESS CONTEXT:
            {json.dumps(business_context, indent=2)}
            
            INDUSTRY BENCHMARKS:
            {json.dumps(industry_benchmarks or {}, indent=2)}
            
            Provide AI recommendations in JSON format:
            {{
                "ai_strategy_recommendations": {{
                    "automation_opportunities": ["specific processes to automate"],
                    "ai_tool_implementations": ["AI tools that would benefit the business"],
                    "data_optimization": ["ways to better leverage business data"],
                    "predictive_capabilities": ["predictive analytics to implement"]
                }},
                "technology_roadmap": {{
                    "immediate_tech_upgrades": ["technology improvements for next 30 days"],
                    "medium_term_implementations": ["technology projects for next 90 days"],
                    "long_term_technology_vision": ["technology strategy for next year"],
                    "integration_priorities": ["system integration priorities"]
                }},
                "performance_optimization": {{
                    "kpi_optimization": ["KPIs to focus on improving"],
                    "measurement_improvements": ["better ways to measure performance"],
                    "feedback_loops": ["feedback mechanisms to implement"],
                    "continuous_improvement": ["ongoing improvement strategies"]
                }},
                "competitive_intelligence": {{
                    "market_positioning": "optimal market positioning strategy",
                    "differentiation_tactics": ["ways to differentiate from competitors"],
                    "innovation_opportunities": ["areas for service innovation"],
                    "market_expansion": ["market expansion recommendations"]
                }},
                "customer_experience_ai": {{
                    "personalization_strategies": ["AI-powered personalization opportunities"],
                    "communication_optimization": ["AI-enhanced customer communication"],
                    "service_prediction": ["predictive service recommendations"],
                    "satisfaction_improvement": ["AI-driven satisfaction improvements"]
                }},
                "financial_ai_insights": {{
                    "pricing_optimization": ["AI-powered pricing strategies"],
                    "cost_prediction": ["predictive cost management"],
                    "cash_flow_forecasting": ["AI-enhanced cash flow predictions"],
                    "investment_guidance": ["AI-recommended business investments"]
                }}
            }}
            """
            
            response = groq_client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an AI strategy consultant specializing in service businesses. Provide cutting-edge AI recommendations that are practical and implementable. Always respond with valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=3000
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logging.error(f"AI recommendations generation failed: {e}")
            return {"error": f"AI recommendations failed: {str(e)}"}
    
    def analyze_business_intelligence_dashboard(self, storage):
        """Generate comprehensive business intelligence dashboard data"""
        try:
            # Get comprehensive business analysis
            business_analysis = self.comprehensive_business_analysis(storage)
            
            # Generate AI recommendations
            ai_recommendations = self.generate_ai_recommendations(business_analysis)
            
            # Combine into dashboard data
            dashboard_data = {
                'timestamp': datetime.now().isoformat(),
                'business_intelligence': business_analysis,
                'ai_recommendations': ai_recommendations,
                'dashboard_insights': {
                    'top_priorities': self._extract_top_priorities(business_analysis),
                    'key_metrics': self._extract_key_metrics(business_analysis),
                    'alerts': self._generate_alerts(business_analysis),
                    'opportunities': self._extract_opportunities(business_analysis)
                }
            }
            
            return dashboard_data
            
        except Exception as e:
            logging.error(f"Business intelligence dashboard generation failed: {e}")
            return {"error": f"Dashboard generation failed: {str(e)}"}
    
    def _extract_top_priorities(self, analysis):
        """Extract top priorities from business analysis"""
        priorities = []
        
        if 'strategic_recommendations' in analysis:
            strategic = analysis['strategic_recommendations']
            
            if 'immediate_actions' in strategic:
                priorities.extend(strategic['immediate_actions'][:3])
            
            if 'monthly_objectives' in strategic:
                priorities.extend(strategic['monthly_objectives'][:2])
        
        return priorities[:5]
    
    def _extract_key_metrics(self, analysis):
        """Extract key metrics for dashboard display"""
        metrics = {}
        
        if 'executive_dashboard' in analysis:
            exec_dashboard = analysis['executive_dashboard']
            metrics['health_score'] = exec_dashboard.get('overall_health_score', 'N/A')
            metrics['performance_grade'] = exec_dashboard.get('performance_grade', 'N/A')
        
        if 'operational_intelligence' in analysis:
            ops = analysis['operational_intelligence']
            if 'efficiency_analysis' in ops:
                metrics['productivity_score'] = ops['efficiency_analysis'].get('productivity_score', 'N/A')
        
        return metrics
    
    def _generate_alerts(self, analysis):
        """Generate alerts based on analysis"""
        alerts = []
        
        if 'executive_dashboard' in analysis:
            critical_issues = analysis['executive_dashboard'].get('critical_issues', [])
            for issue in critical_issues:
                alerts.append({
                    'type': 'critical',
                    'message': issue,
                    'urgency': 'high'
                })
        
        if 'predictive_analytics' in analysis:
            risks = analysis['predictive_analytics'].get('risk_assessment', {}).get('business_risks', [])
            for risk in risks[:2]:  # Top 2 risks
                alerts.append({
                    'type': 'warning',
                    'message': risk,
                    'urgency': 'medium'
                })
        
        return alerts
    
    def _extract_opportunities(self, analysis):
        """Extract opportunities from analysis"""
        opportunities = []
        
        if 'optimization_opportunities' in analysis:
            opt_ops = analysis['optimization_opportunities']
            
            if 'revenue_optimization' in opt_ops:
                revenue_ops = opt_ops['revenue_optimization'].get('quick_wins', [])
                opportunities.extend(revenue_ops[:2])
            
            if 'cost_optimization' in opt_ops:
                cost_ops = opt_ops['cost_optimization'].get('immediate_savings', [])
                opportunities.extend(cost_ops[:2])
        
        return opportunities[:5]

# Initialize the advanced AI analytics service
advanced_ai_analytics = AdvancedAIAnalytics()
