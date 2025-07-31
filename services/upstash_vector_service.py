
"""
Upstash Vector Database Service
Replaces DuckDB with Upstash Vector for similarity search capabilities
"""
import os
import logging
import json
from datetime import datetime
from typing import List, Dict, Optional, Any
from upstash_vector import Index

logger = logging.getLogger(__name__)

class UpstashVectorService:
    def __init__(self):
        self.url = os.environ.get('UPSTASH_VECTOR_REST_URL')
        self.token = os.environ.get('UPSTASH_VECTOR_REST_TOKEN')
        self.readonly_token = os.environ.get('UPSTASH_VECTOR_REST_READONLY_TOKEN')
        
        if not self.url or not self.token:
            raise ValueError("UPSTASH_VECTOR_REST_URL and UPSTASH_VECTOR_REST_TOKEN environment variables are required")
        
        # Initialize the vector index
        self.index = Index(url=self.url, token=self.token)
        self.readonly_index = Index(url=self.url, token=self.readonly_token) if self.readonly_token else self.index
        
        logger.info("✓ Upstash Vector service initialized successfully")

    def upsert_contact(self, contact_id: str, contact_data: Dict, embedding: List[float] = None):
        """Store contact data with vector embedding for similarity search"""
        try:
            # Generate a simple embedding if none provided (for demo purposes)
            if embedding is None:
                # Create a simple text-based embedding from contact data
                text_content = f"{contact_data.get('name', '')} {contact_data.get('email', '')} {contact_data.get('message', '')}"
                embedding = self._simple_text_embedding(text_content)
            
            # Prepare metadata
            metadata = {
                'id': contact_id,
                'name': contact_data.get('name', ''),
                'email': contact_data.get('email', ''),
                'phone': contact_data.get('phone', ''),
                'service': contact_data.get('service', ''),
                'message': contact_data.get('message', ''),
                'created_at': contact_data.get('created_at', datetime.now().isoformat()),
                'status': contact_data.get('status', 'new'),
                'type': 'contact'
            }
            
            # Upsert to vector database
            self.index.upsert(
                vectors=[{
                    'id': contact_id,
                    'vector': embedding,
                    'metadata': metadata
                }]
            )
            
            logger.info(f"Contact upserted to vector DB: {contact_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error upserting contact: {e}")
            return False

    def upsert_service(self, service_id: str, service_data: Dict, embedding: List[float] = None):
        """Store service data with vector embedding"""
        try:
            if embedding is None:
                text_content = f"{service_data.get('name', '')} {service_data.get('description', '')} {service_data.get('category', '')}"
                embedding = self._simple_text_embedding(text_content)
            
            metadata = {
                'id': service_id,
                'name': service_data.get('name', ''),
                'description': service_data.get('description', ''),
                'category': service_data.get('category', ''),
                'price_min': service_data.get('price_min', 0),
                'price_max': service_data.get('price_max', 0),
                'active': service_data.get('active', True),
                'type': 'service'
            }
            
            self.index.upsert(
                vectors=[{
                    'id': service_id,
                    'vector': embedding,
                    'metadata': metadata
                }]
            )
            
            logger.info(f"Service upserted to vector DB: {service_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error upserting service: {e}")
            return False

    def similarity_search(self, query_text: str, limit: int = 10, filter_type: str = None) -> List[Dict]:
        """Perform similarity search on stored vectors"""
        try:
            # Generate embedding for query
            query_embedding = self._simple_text_embedding(query_text)
            
            # Build filter if type specified
            filter_dict = None
            if filter_type:
                filter_dict = {'type': filter_type}
            
            # Query the vector database
            results = self.readonly_index.query(
                vector=query_embedding,
                top_k=limit,
                include_metadata=True,
                filter=filter_dict
            )
            
            # Format results
            formatted_results = []
            for result in results:
                formatted_results.append({
                    'id': result['id'],
                    'score': result['score'],
                    'metadata': result['metadata']
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error performing similarity search: {e}")
            return []

    def get_contacts_by_similarity(self, query: str, limit: int = 10) -> List[Dict]:
        """Find similar contacts using vector search"""
        return self.similarity_search(query, limit, 'contact')

    def get_services_by_similarity(self, query: str, limit: int = 10) -> List[Dict]:
        """Find similar services using vector search"""
        return self.similarity_search(query, limit, 'service')

    def delete_vector(self, vector_id: str) -> bool:
        """Delete a vector by ID"""
        try:
            self.index.delete(ids=[vector_id])
            logger.info(f"Vector deleted: {vector_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting vector: {e}")
            return False

    def get_stats(self) -> Dict:
        """Get database statistics"""
        try:
            stats = self.index.info()
            return {
                'total_vectors': stats.get('vectorCount', 0),
                'dimension': stats.get('dimension', 0),
                'index_size': stats.get('indexSize', 0)
            }
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {'total_vectors': 0, 'dimension': 0, 'index_size': 0}

    def list_all_vectors(self, cursor: str = None, limit: int = 100) -> Dict:
        """List all vectors with pagination"""
        try:
            result = self.readonly_index.range(
                cursor=cursor,
                limit=limit,
                include_metadata=True
            )
            return result
        except Exception as e:
            logger.error(f"Error listing vectors: {e}")
            return {'vectors': [], 'nextCursor': None}

    def _simple_text_embedding(self, text: str, dimension: int = 384) -> List[float]:
        """Generate a simple text embedding using character frequencies (for demo)"""
        import hashlib
        import struct
        
        # Create a hash of the text and convert to vector
        text_hash = hashlib.sha256(text.lower().encode()).digest()
        
        # Convert hash bytes to floats
        embedding = []
        for i in range(0, min(len(text_hash), dimension * 4), 4):
            if i + 4 <= len(text_hash):
                float_val = struct.unpack('f', text_hash[i:i+4])[0]
                embedding.append(float_val)
        
        # Pad or truncate to desired dimension
        while len(embedding) < dimension:
            embedding.append(0.0)
        
        return embedding[:dimension]

    # Legacy compatibility methods for existing codebase
    def insert_contact(self, name: str, email: str, phone: str = None, message: str = None) -> bool:
        """Legacy method - insert contact with auto-generated ID"""
        contact_id = f"contact_{hash(f'{name}{email}{datetime.now().isoformat()}')}"
        contact_data = {
            'name': name,
            'email': email,
            'phone': phone,
            'message': message,
            'created_at': datetime.now().isoformat(),
            'status': 'new'
        }
        return self.upsert_contact(contact_id, contact_data)

    def get_contacts(self) -> List[Dict]:
        """Legacy method - get all contacts"""
        try:
            result = self.list_all_vectors()
            contacts = []
            for vector in result.get('vectors', []):
                metadata = vector.get('metadata', {})
                if metadata.get('type') == 'contact':
                    contacts.append(metadata)
            return contacts
        except Exception as e:
            logger.error(f"Error getting contacts: {e}")
            return []

    def get_services(self) -> List[Dict]:
        """Legacy method - get all services"""
        try:
            result = self.list_all_vectors()
            services = []
            for vector in result.get('vectors', []):
                metadata = vector.get('metadata', {})
                if metadata.get('type') == 'service' and metadata.get('active', True):
                    services.append(metadata)
            return services
        except Exception as e:
            logger.error(f"Error getting services: {e}")
            return []

    def get_bookings(self) -> List[Dict]:
        """Legacy method - placeholder for bookings"""
        # For now, return empty list as we focus on contacts and services
        return []

# Global instance
vector_service = None

def init_upstash_vector_service():
    """Initialize the global Upstash Vector service"""
    global vector_service
    vector_service = UpstashVectorService()
    return vector_service

def get_upstash_vector_service():
    """Get the global Upstash Vector service instance"""
    return vector_service
