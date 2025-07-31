import psycopg2
import psycopg2.extras
import os
import logging
from typing import List, Dict, Optional
from datetime import datetime

class DatabaseService:
    """PostgreSQL database service for authentic data only"""

    def __init__(self):
        self.connection_string = os.environ.get('DATABASE_URL')
        if not self.connection_string:
            raise ValueError("DATABASE_URL environment variable not set")

    def get_connection(self):
        """Get database connection"""
        return psycopg2.connect(self.connection_string)

    def get_all_clients(self) -> List[Dict]:
        """Get all clients from database"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT * FROM clients ORDER BY created_at DESC")
                    return [dict(zip([desc[0] for desc in cur.description], row)) for row in cur.fetchall()]
        except Exception as e:
            logging.error(f"Error fetching clients: {e}")
            return []

    def create_client(self, client_data):
        """Create a new client"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO clients (name, email, phone, address, notes, created_at)
                        VALUES (%s, %s, %s, %s, %s, NOW())
                        RETURNING client_id
                    """, (
                        client_data.get('name'),
                        client_data.get('email'),
                        client_data.get('phone'),
                        client_data.get('address', ''),
                        client_data.get('notes', '')
                    ))
                    client_id = cur.fetchone()[0]
                    conn.commit()
                    return client_id
        except Exception as e:
            logging.error(f"Error creating client: {e}")
            return None

    def update_client(self, client_id, updates):
        """Update an existing client"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    set_clauses = []
                    values = []

                    for key, value in updates.items():
                        if key in ['name', 'email', 'phone', 'address', 'notes']:
                            set_clauses.append(f"{key} = %s")
                            values.append(value)

                    if set_clauses:
                        values.append(client_id)
                        cur.execute(f"""
                            UPDATE clients 
                            SET {', '.join(set_clauses)}, updated_at = NOW()
                            WHERE client_id = %s
                        """, values)
                        conn.commit()
                        return cur.rowcount > 0
                    return False
        except Exception as e:
            logging.error(f"Error updating client: {e}")
            return False

    def get_all_quotes(self) -> List[Dict]:
        """Get all quotes from PostgreSQL"""
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                    cur.execute("SELECT * FROM quotes ORDER BY created_at DESC")
                    return [dict(row) for row in cur.fetchall()]
        except Exception as e:
            logging.error(f"Error fetching quotes: {e}")
            return []

    def get_all_jobs(self) -> List[Dict]:
        """Get all jobs from PostgreSQL"""
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                    cur.execute("SELECT * FROM jobs ORDER BY created_at DESC")
                    return [dict(row) for row in cur.fetchall()]
        except Exception as e:
            logging.error(f"Error fetching jobs: {e}")
            return []

    def get_all_invoices(self) -> List[Dict]:
        """Get all invoices from PostgreSQL"""
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                    cur.execute("SELECT * FROM invoices ORDER BY created_at DESC")
                    return [dict(row) for row in cur.fetchall()]
        except Exception as e:
            logging.error(f"Error fetching invoices: {e}")
            return []

    def get_all_services(self) -> List[Dict]:
        """Get all services from PostgreSQL"""
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                    cur.execute("""
                        SELECT s.*, sc.name as category_name 
                        FROM service_types s 
                        LEFT JOIN service_categories sc ON s.category_id = sc.id 
                        WHERE s.status = 'active'
                        ORDER BY s.name
                    """)
                    return [dict(row) for row in cur.fetchall()]
        except Exception as e:
            logging.error(f"Error fetching services: {e}")
            return []

    def get_dashboard_metrics(self) -> Dict:
        """Get authentic dashboard metrics from PostgreSQL"""
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                    metrics = {}

                    # Total clients
                    cur.execute("SELECT COUNT(*) as count FROM clients")
                    metrics['total_clients'] = cur.fetchone()['count']

                    # Total quotes
                    cur.execute("SELECT COUNT(*) as count FROM quotes")
                    metrics['total_quotes'] = cur.fetchone()['count']

                    # Active jobs
                    cur.execute("SELECT COUNT(*) as count FROM jobs WHERE status IN ('scheduled', 'in_progress')")
                    metrics['active_jobs'] = cur.fetchone()['count']

                    # Total revenue (paid invoices)
                    cur.execute("SELECT COALESCE(SUM(amount_due), 0) as revenue FROM invoices WHERE status = 'paid'")
                    metrics['total_revenue'] = float(cur.fetchone()['revenue'])

                    # Recent contacts (last 7 days)
                    cur.execute("SELECT COUNT(*) as count FROM clients WHERE created_at >= NOW() - INTERVAL '7 days'")
                    metrics['recent_contacts'] = cur.fetchone()['count']

                    return metrics
        except Exception as e:
            logging.error(f"Error fetching dashboard metrics: {e}")
            return {
                'total_clients': 0,
                'total_quotes': 0,
                'active_jobs': 0,
                'total_revenue': 0,
                'recent_contacts': 0
            }

# Global database service instance
database_service = DatabaseService()