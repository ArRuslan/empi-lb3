from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit.visualization import plot_histogram

messages = [
    "Hello there",
    "Are you free today?",
    "You won a prize!",
    "Let's meet",
    "Special discount for you",
    "Call me back",
    "Win a free trip",
    "Important update"
]
search_for = "prize"

target_index = None
for idx, message in enumerate(messages):
    if search_for in message.lower():
        target_index = idx
        break
else:
    raise RuntimeError(f"No messages that contain \"{search_for}\"!")

pattern = format(target_index, "03b")
n = 3

qc = QuantumCircuit(n)

qc.h(range(n))


def oracle(circuit):
    # Інвертуємо ті кубіти, де target має 0 (щоб зробити шаблон = 111)
    for i, bit in enumerate(pattern[::-1]):
        if bit == '0':
            circuit.x(i)

    # Multi-controlled Z: H -> mcx -> H
    circuit.h(n - 1)
    circuit.mcx(list(range(n - 1)), n - 1)
    circuit.h(n - 1)

    # Повертаємо інверсії
    for i, bit in enumerate(pattern[::-1]):
        if bit == '0':
            circuit.x(i)


def diffuser(circuit):
    circuit.h(range(n))
    circuit.x(range(n))

    circuit.h(n - 1)
    circuit.mcx(list(range(n - 1)), n - 1)
    circuit.h(n - 1)

    circuit.x(range(n))
    circuit.h(range(n))


oracle(qc)
diffuser(qc)

oracle(qc)
diffuser(qc)

qc.measure_all()

sim = AerSimulator()
job = sim.run(qc, shots=1024)
result = job.result()
counts = result.get_counts()

print("Results:", counts)
