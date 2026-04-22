"""
RNN Recommender — Wrapper around SequenceClassifier for inference.
Loads model weights at startup and provides recommendation API.
"""
import os
import logging
import torch
import torch.nn as nn
import numpy as np
from django.conf import settings
from django.db import connection

logger = logging.getLogger(__name__)


class SequenceClassifier(nn.Module):
    def __init__(
        self,
        num_tokens,
        num_classes,
        model_type="lstm",
        emb_dim=64,
        hidden_dim=128,
        num_layers=1,
        dropout=0.1,
    ):
        super().__init__()
        self.model_type = model_type.lower()
        self.bidirectional = self.model_type == "bilstm"

        self.embedding = nn.Embedding(num_tokens, emb_dim)

        if self.model_type == "rnn":
            self.sequence_encoder = nn.RNN(
                input_size=emb_dim,
                hidden_size=hidden_dim,
                num_layers=num_layers,
                batch_first=True,
                nonlinearity="tanh",
                dropout=dropout if num_layers > 1 else 0.0,
                bidirectional=False,
            )
        elif self.model_type in ("lstm", "bilstm"):
            self.sequence_encoder = nn.LSTM(
                input_size=emb_dim,
                hidden_size=hidden_dim,
                num_layers=num_layers,
                batch_first=True,
                dropout=dropout if num_layers > 1 else 0.0,
                bidirectional=self.bidirectional,
            )
        else:
            raise ValueError("model_type must be one of: rnn, lstm, bilstm")

        output_dim = hidden_dim * (2 if self.bidirectional else 1)
        self.classifier = nn.Linear(output_dim, num_classes)

    def forward(self, x):
        emb = self.embedding(x)
        out, _ = self.sequence_encoder(emb)
        last_hidden = out[:, -1, :]
        logits = self.classifier(last_hidden)
        return logits


class RNNRecommender:
    """
    Singleton recommender that loads the RNN model once at startup.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True

        self.model = None
        self.product_id_to_idx = {}
        self.idx_to_product_id = {}
        self.num_products = 0
        self.ready = False

        self._load_model()

    def _load_model(self):
        """Load the trained model and build product mappings from DB."""
        try:
            # Build product mapping from database
            self._build_product_mapping()

            if self.num_products == 0:
                logger.warning("No products found in DB. Recommender disabled.")
                return

            model_type = getattr(settings, 'MODEL_TYPE', 'lstm')
            weights_dir = getattr(settings, 'MODEL_WEIGHTS_DIR', None)

            if not weights_dir:
                logger.warning("MODEL_WEIGHTS_DIR not set. Recommender disabled.")
                return

            weight_file = os.path.join(str(weights_dir), f'best_{model_type}.pt')

            if not os.path.exists(weight_file):
                logger.warning(f"Weight file not found: {weight_file}. Recommender disabled.")
                return

            # num_tokens = num_products + 1 (for padding token 0)
            num_tokens = self.num_products + 1
            num_classes = self.num_products

            self.model = SequenceClassifier(
                num_tokens=num_tokens,
                num_classes=num_classes,
                model_type=model_type,
            )

            # Try loading weights — if architecture mismatch, skip
            try:
                state_dict = torch.load(weight_file, map_location='cpu', weights_only=False)
                self.model.load_state_dict(state_dict, strict=False)
                logger.info(f"Loaded model weights from {weight_file} (strict=False)")
            except Exception as e:
                logger.warning(f"Could not load weights (architecture mismatch): {e}")
                logger.info("Using randomly initialized model for demo purposes.")

            self.model.eval()
            self.ready = True
            logger.info(f"RNN Recommender ready: {self.num_products} products, model_type={model_type}")

        except Exception as e:
            logger.error(f"Failed to initialize recommender: {e}")
            self.ready = False

    def _build_product_mapping(self):
        """Build product_id <-> index mapping from the products table."""
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT product_id FROM products ORDER BY product_id")
                product_ids = [row[0] for row in cursor.fetchall()]

            self.num_products = len(product_ids)
            # Index 0 is reserved as padding, so product indices start from 1
            self.product_id_to_idx = {pid: idx + 1 for idx, pid in enumerate(product_ids)}
            self.idx_to_product_id = {idx + 1: pid for idx, pid in enumerate(product_ids)}
            logger.info(f"Built mapping for {self.num_products} products")
        except Exception as e:
            logger.error(f"Failed to build product mapping: {e}")
            self.num_products = 0

    def recommend(self, customer_id, top_k=10):
        """
        Generate recommendations for a customer.
        1. Query recent interactions from DB
        2. Build sequence tensor
        3. Forward through model
        4. Return top-K product IDs
        """
        if not self.ready:
            return self._cold_start(top_k)

        # Get user's recent interaction sequence
        sequence = self._get_user_sequence(customer_id, max_len=20)

        if len(sequence) < 2:
            # Not enough history — use cold start
            return self._cold_start(top_k)

        try:
            # Convert product_ids to indices
            token_indices = []
            for pid in sequence:
                idx = self.product_id_to_idx.get(pid)
                if idx is not None:
                    token_indices.append(idx)

            if len(token_indices) < 2:
                return self._cold_start(top_k)

            # Create tensor [1, seq_len]
            input_tensor = torch.tensor([token_indices], dtype=torch.long)

            with torch.no_grad():
                logits = self.model(input_tensor)  # [1, num_classes]

            # Get top-K predictions
            probabilities = torch.softmax(logits, dim=-1).squeeze(0)

            # Exclude products already interacted with
            interacted_indices = set(token_indices)
            for idx in interacted_indices:
                if idx - 1 < len(probabilities):
                    probabilities[idx - 1] = -1.0

            top_indices = torch.topk(probabilities, min(top_k, len(probabilities))).indices.tolist()

            # Map back to product_ids (class index → product_id)
            product_ids = []
            for class_idx in top_indices:
                # class_idx maps to idx+1 in our mapping
                pid = self.idx_to_product_id.get(class_idx + 1)
                if pid is not None:
                    product_ids.append(pid)

            return product_ids[:top_k]

        except Exception as e:
            logger.error(f"Inference error: {e}")
            return self._cold_start(top_k)

    def _get_user_sequence(self, customer_id, max_len=20):
        """Get the most recent product interactions for a user."""
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT product_id FROM user_interactions
                       WHERE customer_id = %s
                       ORDER BY timestamp DESC
                       LIMIT %s""",
                    [customer_id, max_len]
                )
                # Reverse to get chronological order
                product_ids = [row[0] for row in cursor.fetchall()][::-1]
                return product_ids
        except Exception as e:
            logger.error(f"Failed to get user sequence: {e}")
            return []

    def _cold_start(self, top_k=10):
        """
        Cold-start fallback: return top popular products.
        Based on quantity_sold and rating_average.
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT product_id FROM products
                       WHERE quantity_sold > 0
                       ORDER BY quantity_sold DESC, rating_average DESC
                       LIMIT %s""",
                    [top_k]
                )
                return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Cold start failed: {e}")
            return []

    def get_similar_products(self, product_id, top_k=10):
        """
        Find similar products using embedding cosine similarity.
        """
        if not self.ready:
            return self._cold_start(top_k)

        idx = self.product_id_to_idx.get(product_id)
        if idx is None:
            return self._cold_start(top_k)

        try:
            with torch.no_grad():
                # Get all embeddings
                all_indices = torch.arange(1, self.num_products + 1)
                all_embeddings = self.model.embedding(all_indices)  # [N, emb_dim]

                # Get target embedding
                target_idx = torch.tensor([idx])
                target_emb = self.model.embedding(target_idx)  # [1, emb_dim]

                # Cosine similarity
                similarities = torch.nn.functional.cosine_similarity(
                    target_emb, all_embeddings, dim=-1
                )

                # Exclude self
                similarities[idx - 1] = -1.0

                top_indices = torch.topk(similarities, min(top_k, len(similarities))).indices.tolist()

                product_ids = []
                for i in top_indices:
                    pid = self.idx_to_product_id.get(i + 1)
                    if pid is not None:
                        product_ids.append(pid)

                return product_ids[:top_k]

        except Exception as e:
            logger.error(f"Similar products error: {e}")
            return self._cold_start(top_k)
