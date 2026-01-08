#!/usr/bin/python
#
# Copyright 2018 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
import json
import grpc
from flask import Flask, request, jsonify
import google.generativeai as genai

import demo_pb2
import demo_pb2_grpc

from logger import getJSONLogger

logger = getJSONLogger('compareservice')

# Get product catalog service address from environment
catalog_addr = os.environ.get('PRODUCT_CATALOG_SERVICE_ADDR', '')
if catalog_addr == "":
    raise Exception('PRODUCT_CATALOG_SERVICE_ADDR environment variable not set')

logger.info(f"product catalog address: {catalog_addr}")
channel = grpc.insecure_channel(catalog_addr)
product_catalog_stub = demo_pb2_grpc.ProductCatalogServiceStub(channel)

# Gemini client (optional - only used if GEMINI_API_KEY is set)
gemini_api_key = os.environ.get('GEMINI_API_KEY', '')
gemini_model = None
if gemini_api_key:
    genai.configure(api_key=gemini_api_key)
    gemini_model = genai.GenerativeModel('gemini-1.5-flash-8b')
    logger.info("Gemini client initialized for smart comparison")
else:
    logger.info("GEMINI_API_KEY not set - smart comparison disabled")


def get_smart_recommendation(products, query):
    """
    Use Gemini to analyze products and recommend the best one based on user query.
    """
    if not gemini_model:
        return None

    # Build product descriptions for the prompt
    product_descriptions = []
    for p in products:
        price = f"${p['price']['units']}.{p['price']['nanos'] // 10000000:02d}"
        product_descriptions.append(
            f"- {p['name']} (ID: {p['id']}): {p['description']} | Price: {price} | Categories: {', '.join(p['categories'])}"
        )

    products_text = "\n".join(product_descriptions)

    prompt = f"""A customer is comparing products and has a specific need.

Customer's query: "{query}"

Available products:
{products_text}

Based on the customer's query, which product would you recommend and why?
Respond ONLY with valid JSON (no other text) in this format:
{{"recommended_id": "THE_PRODUCT_ID", "reason": "Brief explanation of why this product best matches their needs"}}
"""

    try:
        response = gemini_model.generate_content(prompt)
        result = json.loads(response.text)
        return result
    except Exception as e:
        logger.error(f"Gemini API error: {e}")
        return None


def create_app():
    app = Flask(__name__)

    @app.route('/health', methods=['GET'])
    def health():
        return jsonify({"status": "healthy"}), 200

    @app.route('/compare', methods=['POST'])
    def compare_products():
        """
        Compare 2-3 products with optional smart recommendation.
        Request body: { "product_ids": ["id1", "id2"], "query": "optional user query" }
        Response: { "products": [...], "summary": "...", "recommendation": {...} }
        """
        data = request.get_json()

        if not data or 'product_ids' not in data:
            return jsonify({"error": "product_ids required"}), 400

        product_ids = data['product_ids']
        query = data.get('query', '')  # Optional query for smart comparison

        # Validate: must have 2-3 products
        if len(product_ids) < 2:
            return jsonify({"error": "At least 2 products required for comparison"}), 400
        if len(product_ids) > 3:
            return jsonify({"error": "Maximum 3 products allowed for comparison"}), 400

        logger.info(f"[CompareProducts] comparing products: {product_ids}, query: {query}")

        # Fetch product details from ProductCatalogService
        products = []
        cheapest = None
        cheapest_price = None

        for product_id in product_ids:
            try:
                product = product_catalog_stub.GetProduct(
                    demo_pb2.GetProductRequest(id=product_id)
                )

                product_data = {
                    "id": product.id,
                    "name": product.name,
                    "description": product.description,
                    "picture": product.picture,
                    "price": {
                        "currency_code": product.price_usd.currency_code,
                        "units": product.price_usd.units,
                        "nanos": product.price_usd.nanos
                    },
                    "categories": list(product.categories)
                }
                products.append(product_data)

                # Track cheapest product
                total_price = product.price_usd.units * 1e9 + product.price_usd.nanos
                if cheapest_price is None or total_price < cheapest_price:
                    cheapest_price = total_price
                    cheapest = product_data

            except grpc.RpcError as e:
                logger.error(f"Failed to get product {product_id}: {e}")
                return jsonify({"error": f"Product not found: {product_id}"}), 404

        # Generate basic summary (cheapest)
        summary = ""
        if cheapest:
            price_str = f"${cheapest['price']['units']}.{cheapest['price']['nanos'] // 10000000:02d}"
            summary = f"{cheapest['name']} is the cheapest option at {price_str}"

        # Get smart recommendation if query provided
        recommendation = None
        if query and gemini_model:
            recommendation = get_smart_recommendation(products, query)
            logger.info(f"[CompareProducts] smart recommendation: {recommendation}")

        logger.info(f"[CompareProducts] returning {len(products)} products")

        response_data = {
            "products": products,
            "summary": summary
        }

        if recommendation:
            response_data["recommendation"] = recommendation

        return jsonify(response_data)

    return app


if __name__ == "__main__":
    app = create_app()
    port = os.environ.get('PORT', '8080')
    logger.info(f"Starting compareservice on port {port}")
    app.run(host='0.0.0.0', port=int(port))
