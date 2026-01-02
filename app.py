import streamlit as st
import simpy
import random
import pandas as pd
import matplotlib.pyplot as plt

# =========================
# PARAMETER SIMULASI
# =========================
RANDOM_SEED = 42
SIM_TIME = 1000
MIN_INTERARRIVAL = 5
MAX_INTERARRIVAL = 15
MIN_LOADING = 10
MAX_LOADING = 30

# =========================
# FUNGSI SIMULASI
# =========================
def run_simulation(num_docks):
    random.seed(RANDOM_SEED)
    env = simpy.Environment()
    dock = simpy.Resource(env, capacity=num_docks)
    records = []

    def truck(env, truck_id):
        arrival = env.now
        with dock.request() as req:
            yield req
            start = env.now
            waiting = start - arrival
            loading = random.randint(MIN_LOADING, MAX_LOADING)
            yield env.timeout(loading)
            finish = env.now

            records.append({
                "truck_id": truck_id,
                "arrival_time": arrival,
                "start_loading": start,
                "finish_time": finish,
                "waiting_time": waiting,
                "system_time": finish - arrival
            })

    def generator(env):
        i = 0
        while True:
            i += 1
            env.process(truck(env, f"Truck-{i}"))
            yield env.timeout(random.randint(MIN_INTERARRIVAL, MAX_INTERARRIVAL))

    env.process(generator(env))
    env.run(until=SIM_TIME)

    return pd.DataFrame(records)

# =========================
# STREAMLIT UI
# =========================
st.title("🚚 Simulasi Sistem Antrean Truk Gudang Logistik")
st.write("Discrete-Event Simulation menggunakan **SimPy**")

dock_choice = st.selectbox(
    "Pilih Jumlah Dock:",
    [1, 2]
)

if st.button("Jalankan Simulasi"):
    df = run_simulation(dock_choice)

    st.subheader("📊 Statistik Utama")
    st.write(f"Jumlah Truk Diproses: {len(df)}")
    st.write(f"Rata-rata Waktu Tunggu: {df['waiting_time'].mean():.2f} menit")
    st.write(f"Waktu Tunggu Maksimum: {df['waiting_time'].max():.2f} menit")

    st.subheader("📋 Data Truk (Preview)")
    st.dataframe(df.head(10))

    # =========================
    # GRAFIK 1: Histogram Waiting Time
    # =========================
    st.subheader("📈 Histogram Waktu Tunggu")
    fig1, ax1 = plt.subplots()
    ax1.hist(df['waiting_time'], bins=15)
    ax1.set_xlabel("Menit")
    ax1.set_ylabel("Frekuensi")
    st.pyplot(fig1)

    # =========================
    # GRAFIK 2: Waiting Time per Truk
    # =========================
    st.subheader("📉 Waktu Tunggu per Urutan Truk")
    fig2, ax2 = plt.subplots()
    ax2.plot(df.index + 1, df['waiting_time'], marker='o')
    ax2.set_xlabel("Urutan Truk")
    ax2.set_ylabel("Menit")
    st.pyplot(fig2)

    # =========================
    # GRAFIK 3: System Time
    # =========================
    st.subheader("⏱️ Distribusi Total Waktu di Sistem")
    fig3, ax3 = plt.subplots()
    ax3.hist(df['system_time'], bins=15)
    ax3.set_xlabel("Menit")
    ax3.set_ylabel("Frekuensi")
    st.pyplot(fig3)

    st.success("Simulasi selesai dijalankan.")
