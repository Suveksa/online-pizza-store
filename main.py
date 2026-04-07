import os 
import csv
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageDraw

# Student Name: [Subhekshya Acharya]
# Student ID: [w2122501]

# Load pizza prices from a CSV file
def load_pizza_prices(csv_file):
    pizza_prices = {}
    try:
        with open(csv_file, mode='r') as file:
            reader = csv.reader(file)
            for row in reader:
                name, price = row
                pizza_prices[name.strip()] = float(price.strip())
    except Exception as e:
        print(f"Error reading pizza prices CSV: {e}")
    return pizza_prices

# Save images from the given directory and resize them
def save_images(path, image_dict):
    for file in os.listdir(path):
        name, ext = os.path.splitext(file)
        if ext.lower() == ".jpg":
            image_path = os.path.join(path, file)
            img = Image.open(image_path).resize((100, 100))

            # Optional: create circular mask
            mask = Image.new('L', img.size, 0)
            draw = ImageDraw.Draw(mask)
            draw.ellipse((0, 0) + img.size, fill=255)
            img.putalpha(mask)

            # Convert to RGBA for transparency
            img = img.convert("RGBA")

            # Create label background
            overlay = Image.new("RGBA", img.size, (255, 255, 255, 0))
            draw = ImageDraw.Draw(overlay)
            draw.rectangle([(0, img.size[1] - 25), (img.size[0], img.size[1])], fill=(255, 255, 255, 180))
            draw.text((5, img.size[1] - 22), name, fill="black")

            combined = Image.alpha_composite(img, overlay)

            image_dict[name] = ImageTk.PhotoImage(combined)

# Display pizza images as buttons in the pizza display frame
def pizza_images_as_buttons(images, pizza_item_details_frame, item_details_frame, order_details_frame, pizza_cart, pizza_prices):
    row, col = 0, 0
    for name, img in images.items():
        button = ttk.Button(pizza_item_details_frame, image=img)
        button.grid(row=row, column=col, padx=5, pady=5)
        button.configure(command=lambda n=name: load_image_in_frame(n, images[n], item_details_frame, order_details_frame, pizza_cart, pizza_prices))
        col += 1
        if col == 6:
            col = 0
            row += 1

# Load pizza details into the frame when a pizza is clicked
def load_image_in_frame(name, image, item_details_frame, order_details_frame, pizza_cart, pizza_prices):
    clear_frame(item_details_frame)

    # Set black background
    item_details_frame.configure(bg="black")

    # Pizza Image
    img_label = tk.Label(item_details_frame, image=image, bg="black")
    img_label.grid(row=0, column=0, padx=10, pady=10, sticky="nw")

    # Pizza Name beside image
    name_label = tk.Label(item_details_frame, text=name, font=("Arial", 14), bg="black", fg="white")
    name_label.grid(row=0, column=1, padx=10, sticky="nw")

    # Price below image
    price_label = tk.Label(item_details_frame, text=f"Price: £{pizza_prices[name]:.2f}", bg="white", fg="black")
    price_label.grid(row=1, column=0, padx=10, sticky="w")

    # Quantity beside price
    qty_label = tk.Label(item_details_frame, text="Quantity:", bg="black", fg="white")
    qty_label.grid(row=1, column=1, sticky="e")

    qty_spin = tk.Spinbox(item_details_frame, from_=1, to=10)
    qty_spin.grid(row=1, column=2, sticky="w", padx=5)

    # Buttons at bottom
    def add_to_cart():
        qty = int(qty_spin.get())
        pizza_cart[name] = {"image": image, "quantity": qty, "price": pizza_prices[name]}
        update_order_details_frame(order_details_frame, pizza_cart)
        clear_frame(item_details_frame)

    ttk.Button(item_details_frame, text="Cancel", command=lambda: clear_frame(item_details_frame)).grid(
        row=3, column=0, pady=10, padx=10, sticky="w")
    ttk.Button(item_details_frame, text="Add to Cart", command=add_to_cart).grid(
        row=3, column=2, pady=10, padx=10, sticky="e")
    
# Update the order details frame with pizza items in the cart
def update_order_details_frame(order_details_frame, pizza_cart):
    clear_frame(order_details_frame)
    row = 0
    total = 0

    # Heading
    tk.Label(order_details_frame, text="Your order details:", font=("Arial", 14, "bold"), bg="green", fg="white").grid(
        row=row, column=0, columnspan=3, pady=5, padx=4)
    row += 1

    for name, details in pizza_cart.items():
        qty = details["quantity"]
        price = details["price"]
        line_total = qty * price
        total += line_total

        # Only display image, quantity and total
        tk.Label(order_details_frame, image=details["image"], bg="green").grid(row=row, column=0, padx=5, pady=5, sticky="w")
        tk.Label(order_details_frame, text=f"Qty: {qty}", bg="white", fg="black", font=("Arial", 11)).grid(row=row, column=1, sticky="w", padx=5)
        tk.Label(order_details_frame, text=f"Total: £{line_total:.2f}", bg="white", fg="black", font=("Arial", 11)).grid(row=row, column=2, sticky="e", padx=5)
        row += 1

    # Grand total
    tk.Label(order_details_frame, text=f"Grand Total: £{total:.2f}", font=("Arial", 14, "bold"),
             bg="white", fg="black").grid(row=row, column=0, columnspan=3, pady=10)

    # Cancel and Confirm buttons
    ttk.Button(order_details_frame, text="Cancel",
               command=lambda: clear_cart(order_details_frame, pizza_cart)).grid(row=row + 1, column=1, pady=10)

    ttk.Button(order_details_frame, text="Confirm",
               command=lambda: confirm_order(order_details_frame, pizza_cart)).grid(row=row + 1, column=2, pady=10)

# Clear all frames in the GUI
def clear_all_frames(pizza_item_details_frame, item_details_frame, order_details_frame, pizza_cart):
    clear_frame(pizza_item_details_frame)
    clear_frame(item_details_frame)
    clear_cart(order_details_frame, pizza_cart)

# Clear the contents of a given frame
def clear_frame(frame):
    for widget in frame.winfo_children():
        widget.destroy()

# Clear the cart and update the order details frame
def clear_cart(order_details_frame, pizza_cart):
    pizza_cart.clear()
    clear_frame(order_details_frame)
    tk.Label(order_details_frame, text="Your cart is empty", bg="green").pack()

# Confirm the order and clear the cart
def confirm_order(order_details_frame, pizza_cart):
    pizza_cart.clear()
    clear_frame(order_details_frame)
    tk.Label(order_details_frame, text="Order successfully placed!", bg="green").pack()

# Placeholder functions for Add and Delete Pizza (Admin functionality)
def add_pizza():
    print("Add Pizza button activated")

def del_pizza():
    print("Delete Pizza button activated")

# Quit the application with confirmation
def quitApp(myApp):
    if messagebox.askokcancel("Quit", "Do you want to quit?"):
        myApp.destroy()

# Configure default style for buttons
def configure_style():
    style = ttk.Style()
    style.configure("TButton", font=("Arial", 12))

# Create the frames in the GUI
def create_frames(myApp):
    frames = {}

    # Create the menu frame as before
    frames["menu"] = tk.LabelFrame(myApp, text="Menu", bg="light grey", width=200, height=80)
    frames["menu"].pack(padx=10, pady=5, fill="x")

    # Create a container frame for side-by-side red and black frames
    container_frame = tk.Frame(myApp)
    container_frame.pack( fill="both", expand=True)

    frames["pizza"] = tk.LabelFrame(container_frame, text="Pizza Items", bg="red")
    frames["details"] = tk.LabelFrame(container_frame, text="Item Details", bg="black", fg="white")
    frames["cart"] = tk.LabelFrame(myApp, text="Order Details", bg="green")

    # Grid layout for side-by-side frames
    frames["pizza"].grid(row=0, column=0, pady=0, sticky="nsew")
    frames["details"].grid(row=0, column=1, pady=0, sticky="nsew")

    container_frame.grid_rowconfigure(0, weight=1)
    container_frame.grid_columnconfigure(0, weight=2)  # Pizza frame wider
    container_frame.grid_columnconfigure(1, weight=1)  # Item details frame

    # Pack the cart frame as before
    frames["cart"].pack(padx=0, pady=0, fill="both", expand=True)

    return frames


# Create and display buttons in the menu frame
def create_buttons(frame, myApp, allPizzaDict, pizza_item_details_frame, item_details_frame, order_details_frame, pizza_cart, pizza_prices):
    show_btn = ttk.Button(frame, text="Show All Pizzas")
    clear_btn = ttk.Button(frame, text="Clear All Pizzas")
    quit_btn = ttk.Button(frame, text="Quit", command=lambda: quitApp(myApp))
    add_btn = ttk.Button(frame, text="Add New", command=add_pizza)
    del_btn = ttk.Button(frame, text="Delete", command=del_pizza)

    show_btn.grid(row=0, column=0, padx=5)
    clear_btn.grid(row=0, column=1, padx=6)
    quit_btn.grid(row=0, column=2, padx=5)
    add_btn.grid(row=0, column=3, padx=5)
    del_btn.grid(row=0, column=4, padx=5)

    clear_btn.state(["disabled"])  # Disable Clear All initially

    # When "Show All Pizzas" is clicked
    def on_show():
        pizza_images_as_buttons(allPizzaDict, pizza_item_details_frame, item_details_frame, order_details_frame, pizza_cart, pizza_prices)
        clear_btn.state(["!disabled"])  # Enable Clear All

    # When "Clear All Pizzas" is clicked
    def on_clear():
        clear_all_frames(pizza_item_details_frame, item_details_frame, order_details_frame, pizza_cart)
        clear_btn.state(["disabled"])  # Disable Clear All again

    show_btn.configure(command=on_show)
    clear_btn.configure(command=on_clear)

# Main function to run the application
def main():
    myApp = tk.Tk()
    myApp.title("Online Pizza Store by Subhekshya Acharya-w2122501")
    myApp.geometry("1200x850")
   

    configure_style()
    frames = create_frames(myApp)

    pathAllPizza = 'allPizza/'  # This make sure the folder exists with pizza images
    pizza_prices_csv = "pizza_prices.csv"  # Ensure this CSV file exists in the working directory

    allPizzaDict, pizza_cart = {}, {}
    pizza_prices = load_pizza_prices(pizza_prices_csv)
    save_images(pathAllPizza, allPizzaDict)

    create_buttons(frames["menu"], myApp, allPizzaDict, frames["pizza"], frames["details"], frames["cart"], pizza_cart, pizza_prices)

    myApp.mainloop()

main()
