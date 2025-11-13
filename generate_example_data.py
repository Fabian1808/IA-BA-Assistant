"""
Example data generator for testing AI-BA Assistant
Creates sample sales data
"""
import csv
import os
from datetime import datetime, timedelta
import random

# Sample data
regions = ["Norte", "Sur", "Este", "Oeste"]
products = ["Laptop", "Mouse", "Teclado", "Monitor", "Escritorio"]
customers = [f"Cliente_{i}" for i in range(1, 51)]

def generate_sample_csv(filename: str = "ejemplo_ventas.csv", rows: int = 1000):
    """Generate sample sales data CSV"""
    
    os.makedirs("backend/uploads/example", exist_ok=True)
    filepath = f"backend/uploads/example/{filename}"
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        # Header
        writer.writerow([
            "identificador",
            "Monto",
            "Region",
            "Fecha Pedido",
            "Producto",
            "Cantidad"
        ])
        
        # Generate data
        start_date = datetime(2023, 1, 1)
        
        for i in range(rows):
            # Sometimes add spacing/formatting issues for realism
            customer_id = f"CUST{str(i+1).zfill(5)}"
            
            amount = random.randint(100, 5000)
            # Sometimes add currency symbols
            if random.random() < 0.3:
                amount_str = f"${amount}"
            else:
                amount_str = str(amount)
            
            region = random.choice(regions)
            # Sometimes add trailing space (whitespace issue)
            if random.random() < 0.2:
                region = region + " "
            
            date = start_date + timedelta(days=random.randint(0, 365))
            
            product = random.choice(products)
            
            qty = random.randint(1, 10)
            
            # Sometimes skip fields (missing values)
            if random.random() < 0.05:
                amount_str = ""
            if random.random() < 0.02:
                region = ""
            
            writer.writerow([
                customer_id,
                amount_str,
                region,
                date.strftime("%d/%m/%Y"),
                product,
                qty
            ])
    
    print(f"✅ Archivo de ejemplo creado: {filepath}")
    return filepath


if __name__ == "__main__":
    generate_sample_csv()
