import customtkinter as ctk
import speedtest
import threading
import requests
import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Internet Speed Test Pro")
app.geometry("800x650")

download_speeds = []

# ---------------- ISP INFO ---------------- #

def get_network_info():
    try:
        data = requests.get("https://ipinfo.io/json").json()
        ip = data["ip"]
        isp = data["org"]
        city = data["city"]

        info_label.configure(
            text=f"IP: {ip} | ISP: {isp} | Location: {city}"
        )

    except:
        info_label.configure(text="Network info unavailable")

# ---------------- SPEED TEST ---------------- #

def start_test():

    status_label.configure(text="Running Speed Test...")
    start_btn.configure(state="disabled")

    thread = threading.Thread(target=run_test)
    thread.start()

def run_test():

    try:

        st = speedtest.Speedtest()

        status_label.configure(text="Finding server...")
        st.get_best_server()

        status_label.configure(text="Testing Download...")

        download = st.download()
        download_mbps = download/1_000_000

        status_label.configure(text="Testing Upload...")

        upload = st.upload()
        upload_mbps = upload/1_000_000

        ping = st.results.ping

        download_label.configure(text=f"Download: {download_mbps:.2f} Mbps")
        upload_label.configure(text=f"Upload: {upload_mbps:.2f} Mbps")
        ping_label.configure(text=f"Ping: {ping:.2f} ms")

        download_speeds.append(download_mbps)

        update_graph()

        add_history(download_mbps,upload_mbps,ping)

        status_label.configure(text="Test Completed")

    except Exception as e:

        status_label.configure(text=f"Error: {e}")

    start_btn.configure(state="normal")

# ---------------- GRAPH ---------------- #

def update_graph():

    ax.clear()

    ax.plot(download_speeds, marker="o")

    ax.set_title("Download Speed History")
    ax.set_ylabel("Mbps")

    canvas.draw()

# ---------------- HISTORY ---------------- #

def add_history(d,u,p):

    time = datetime.datetime.now().strftime("%H:%M:%S")

    history.insert(
        "end",
        f"{time} | Down {d:.2f} Mbps | Up {u:.2f} Mbps | Ping {p:.1f} ms"
    )

# ---------------- SAVE ---------------- #

def save_results():

    with open("speed_results.txt","w") as f:

        for item in history.get(0,"end"):
            f.write(item+"\n")

    status_label.configure(text="Results saved to file")

# ---------------- UI ---------------- #

title = ctk.CTkLabel(app,text="Internet Speed Test Pro",
                     font=("Arial",30,"bold"))
title.pack(pady=15)

info_label = ctk.CTkLabel(app,text="Loading network info...")
info_label.pack()

get_network_info()

start_btn = ctk.CTkButton(app,text="Start Speed Test",
                          command=start_test)
start_btn.pack(pady=10)

download_label = ctk.CTkLabel(app,text="Download: -- Mbps")
download_label.pack()

upload_label = ctk.CTkLabel(app,text="Upload: -- Mbps")
upload_label.pack()

ping_label = ctk.CTkLabel(app,text="Ping: -- ms")
ping_label.pack()

status_label = ctk.CTkLabel(app,text="Ready")
status_label.pack(pady=10)

save_btn = ctk.CTkButton(app,text="Save Results",
                         command=save_results)
save_btn.pack(pady=5)

history = ctk.CTkTextbox(app,width=600,height=150)
history.pack(pady=15)

# ---------------- GRAPH AREA ---------------- #

fig, ax = plt.subplots()

canvas = FigureCanvasTkAgg(fig,master=app)

canvas.get_tk_widget().pack()

app.mainloop()