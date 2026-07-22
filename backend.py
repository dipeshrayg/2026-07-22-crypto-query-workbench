# -*- coding: utf-8 -*-
import json
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer

# SQLite database setup

db_file = 'crypto_query_workbench.db'

# Create a simple database for demonstration purposes

def initialize_database():
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    # Example table creation
    cursor.execute('''CREATE TABLE IF NOT EXISTS sample_table (
                        id INTEGER PRIMARY KEY,
                        value TEXT
                      );''')

    # Insert some dummy data
    cursor.executemany('INSERT OR IGNORE INTO sample_table (id, value) VALUES (?, ?);',
                       [(1, 'alpha'), (2, 'beta'), (3, 'gamma'), (4, 'delta')])

    conn.commit()
    conn.close()

# Query optimization logic (placeholder for more advanced algorithms)
def optimize_query(input_query):
    """
    Optimize the input query by applying simple transformations.
    In production, this can be replaced by more sophisticated DPLL or information-theoretic logic.
    """
    # For demonstration: assume the query is aimed at filtering `sample_table`
    optimized_query = f"SELECT * FROM sample_table WHERE value LIKE '%{input_query}%';"
    return optimized_query

# Process the optimized query against the database
def execute_query(optimized_query):
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    try:
        cursor.execute(optimized_query)
        results = cursor.fetchall()
    except sqlite3.Error as e:
        results = {"error": str(e)}
    finally:
        conn.close()

    return results

# HTTP Request Handler class
class RequestHandler(BaseHTTPRequestHandler):
    def _set_headers(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()

    def do_POST(self):
        if self.path == '/optimize-query':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)

            try:
                request_data = json.loads(post_data)
                input_query = request_data.get('query', '').strip()

                if not input_query:
                    response = {"error": "Query cannot be empty."}
                else:
                    # Optimize the query
                    optimized_query = optimize_query(input_query)

                    # Execute optimized query
                    results = execute_query(optimized_query)

                    if isinstance(results, dict) and "error" in results:
                        response = {"error": results["error"]}
                    else:
                        response = {
                            "original_query": input_query,
                            "optimized_query": optimized_query,
                            "results": results
                        }

            except json.JSONDecodeError:
                response = {"error": "Invalid JSON format."}

            self._set_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))

        else:
            self.send_error(404, 'Not Found: The requested resource was not found. (404)')

# Start the HTTP server
def run_server(server_class=HTTPServer, handler_class=RequestHandler, port=8000):
    initialize_database()
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"Starting server on port {port}. Use <Ctrl-C> to stop.")
    httpd.serve_forever()

if __name__ == '__main__':
    try:
        run_server()
    except KeyboardInterrupt:
        print("\nShutting down server.")