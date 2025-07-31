"""
Models and storage classes for the Indoor Comfort Systems application.
This module provides compatibility wrappers and storage interfaces.
"""

import os
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional
from services.storage_service import StorageService
from services.duckdb_service import DuckDBService

class HandymanStorage:
    """
    Main storage interface for the Indoor Comfort Systems application.
    Provides unified access to DuckDB and file-based storage.
    """
    
    def __init__(self):
        self.storage_service = StorageService()
        self.db_service = DuckDBService()
        self.data_dir = "data"
        self.ensure_data_directory()
    
    def ensure_data_directory(self):
        """Ensure data directory exists"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    # Contact methods
    def get_all_contacts(self) -> List[Dict]:
        """Get all contacts"""
        return self.storage_service.get_all_contacts()
    
    def add_contact(self, contact_data: Dict) -> Dict:
        """Add new contact"""
        return self.storage_service.add_contact(contact_data)
    
    def get_contact_by_id(self, contact_id: str) -> Optional[Dict]:
        """Get contact by ID"""
        return self.storage_service.get_contact_by_id(contact_id)
    
    # Quote methods
    def get_all_quotes(self) -> List[Dict]:
        """Get all quotes from storage"""
        return self._load_json_file('quotes.json')
    
    def add_quote(self, quote_data: Dict) -> Dict:
        """Add new quote"""
        quotes = self.get_all_quotes()
        quote_data['id'] = f"Q{len(quotes) + 1:04d}"
        quote_data['created_at'] = datetime.now().isoformat()
        quotes.append(quote_data)
        self._save_json_file('quotes.json', quotes)
        return quote_data
    
    def _save_quotes_to_file(self, quotes: List[Dict]):
        """Save quotes to file"""
        self._save_json_file('quotes.json', quotes)
    
    # Invoice methods
    def get_all_invoices(self) -> List[Dict]:
        """Get all invoices from storage"""
        return self._load_json_file('invoices.json')
    
    def add_invoice(self, invoice_data: Dict) -> Dict:
        """Add new invoice"""
        invoices = self.get_all_invoices()
        invoice_data['id'] = f"INV{len(invoices) + 1:04d}"
        invoice_data['invoice_number'] = f"INV-{len(invoices) + 1:04d}"
        invoice_data['created_at'] = datetime.now().isoformat()
        invoices.append(invoice_data)
        self._save_json_file('invoices.json', invoices)
        return invoice_data
    
    # Job methods
    def get_all_jobs(self) -> List[Dict]:
        """Get all jobs from storage"""
        return self._load_json_file('jobs.json')
    
    def add_job(self, job_data: Dict) -> Dict:
        """Add new job"""
        jobs = self.get_all_jobs()
        job_data['id'] = f"J{len(jobs) + 1:04d}"
        job_data['created_at'] = datetime.now().isoformat()
        jobs.append(job_data)
        self._save_json_file('jobs.json', jobs)
        return job_data
    
    # Payment methods
    def get_all_payments(self) -> List[Dict]:
        """Get all payments from storage"""
        return self._load_json_file('payments.json')
    
    def log_payment(self, payment_data: Dict) -> bool:
        """Log payment transaction"""
        return self.storage_service.log_payment(payment_data)
    
    # Generic JSON file operations
    def _load_json_file(self, filename: str) -> List[Dict]:
        """Load data from JSON file"""
        filepath = os.path.join(self.data_dir, filename)
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    data = json.load(f)
                    return data if isinstance(data, list) else []
            return []
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logging.error(f"Error loading {filename}: {e}")
            return []
    
    def _save_json_file(self, filename: str, data: List[Dict]):
        """Save data to JSON file"""
        filepath = os.path.join(self.data_dir, filename)
        try:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            logging.debug(f"Saved {len(data)} records to {filename}")
        except Exception as e:
            logging.error(f"Error saving {filename}: {e}")
    
    def load_data(self, filename: str) -> List[Dict]:
        """Load data from JSON file - compatibility method"""
        return self._load_json_file(filename)
    
    def save_data(self, filename: str, data: List[Dict]) -> bool:
        """Save data to JSON file - compatibility method"""
        try:
            self._save_json_file(filename, data)
            return True
        except Exception:
            return False