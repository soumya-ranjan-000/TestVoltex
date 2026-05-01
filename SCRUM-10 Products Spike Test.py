from locust import HttpUser, task, constant

class ProductsSpikeUser(HttpUser):
    """
    Locust user class for the SCRUM-10 Products Spike Test.

    This class simulates users hitting the product listing API
    to perform a spike performance test. It aims to hit the endpoint
    as fast as possible to measure maximum throughput and identify
    potential bottlenecks under sudden load.

    Service Level Objectives (SLOs) for this test:
    - p95 Response Time: < 500ms
    """
    # The base URL for the API endpoints.
    host = "https://dummyjson.com"

    # For a spike test aiming for maximum throughput and no specific
    # target RPS, `constant(0)` ensures users execute tasks continuously
    # with no wait time between requests. This pushes the system to its limits.
    wait_time = constant(0)

    def on_start(self):
        """
        on_start is called when a User starts to simulate a user.
        It's a good place to handle authentication or initial setup.
        """
        # Disable SSL certificate verification. This is often useful in
        # test/staging environments that might use self-signed certificates
        # or have specific proxy configurations.
        self.client.verify = False

        # According to the scenario, authentication is not required for this endpoint.
        # If it were, this is where you'd add headers (e.g., Bearer token)
        # or perform a login request.

    @task
    def get_all_products(self):
        """
        Tests the GET /products endpoint to retrieve a list of all products.

        This task simulates a user browsing the main product catalog,
        requesting the full list of available products.
        """
        # Define the specific path for the products endpoint.
        endpoint_path = "/products"

        # Make a GET request to the products endpoint.
        # `catch_response=True` is mandatory for custom success/failure handling.
        # `name` is used to group statistics in Locust's UI for better readability.
        with self.client.get(endpoint_path, catch_response=True, name="/products [GET]") as resp:
            # Check if the HTTP response status code is 200 (OK).
            if resp.status_code == 200:
                # If the response is 200, explicitly mark the request as successful.
                resp.success()
                # Additional validation can be added here, e.g., checking JSON content:
                # try:
                #     products_data = resp.json()
                #     if "products" not in products_data:
                #         resp.failure("Response missing 'products' key")
                #     elif not isinstance(products_data["products"], list):
                #         resp.failure("'products' key is not a list")
                # except Exception as e:
                #     resp.failure(f"JSON parsing or content validation failed: {e}")
            else:
                # If the status code is not 200, mark the request as a failure.
                # Provide a descriptive message including the actual status code
                # and a snippet of the response text for debugging purposes.
                resp.failure(f"Expected 200, got {resp.status_code}: {resp.text[:100]}")

# Note on Traffic Profile (Spike Stages):
# The specified traffic profile (stages: 10s @ 2 VUs, 100s @ 2 VUs, 10s @ 0 VUs)
# is configured externally when running Locust. This script defines the user behavior,
# but the number of users, spawn rate, and total run time are controlled via
# Locust CLI arguments (e.g., --users, --spawn-rate, --run-time) or a programmatic
# runner that manages the stages dynamically. This script ensures users
# execute tasks as fast as possible (`wait_time = constant(0)`) to achieve maximum
# throughput under the defined load profile.