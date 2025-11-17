import matplotlib.pyplot as plt
import os

def generate_accuracy_chart():
    # Data Hasil Evaluasi Final
    labels = ['Accurate', 'Partial', 'Inaccurate']
    sizes = [18, 2, 0]
    colors = ['#4CAF50', '#FFC107', '#F44336'] # Green, Amber, Red
    explode = (0.1, 0, 0)  # explode the 1st slice (Accurate)

    # Filter out zero values for cleaner chart
    filtered_labels = []
    filtered_sizes = []
    filtered_colors = []
    filtered_explode = []
    
    for i in range(len(sizes)):
        if sizes[i] > 0:
            filtered_labels.append(labels[i])
            filtered_sizes.append(sizes[i])
            filtered_colors.append(colors[i])
            filtered_explode.append(explode[i])

    # Buat Pie Chart
    plt.figure(figsize=(8, 6))
    patches, texts, autotexts = plt.pie(
        filtered_sizes, 
        explode=filtered_explode, 
        labels=filtered_labels, 
        colors=filtered_colors,
        autopct='%1.1f%%', 
        shadow=True, 
        startangle=140
    )
    
    # Styling text
    for text in texts:
        text.set_fontsize(12)
    for autotext in autotexts:
        autotext.set_fontsize(12)
        autotext.set_color('white')
        autotext.set_weight('bold')

    plt.title(f'Akurasi Chatbot PPID (n={sum(sizes)})', fontsize=14, fontweight='bold')
    plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
    
    # Save path
    output_dir = "/home/faishal/chatbot-whatsapp-ppid/artefak/figures"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "accuracy_chart.png")
    
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✅ Chart saved to: {output_path}")

if __name__ == "__main__":
    generate_accuracy_chart()
