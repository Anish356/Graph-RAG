import google.generativeai as genai
from PIL import Image
import io

# 🔹 Configure API Key (Replace with your actual key)
API_KEY = ""
genai.configure(api_key=API_KEY)

# 🔹 Load Gemini Model
model = genai.GenerativeModel("gemini-1.5-flash")



def generate_streaming_response(prompt):
    """Generate a streaming text response from Gemini AI."""
    stream_response = model.generate_content(prompt, stream=True)
    for chunk in stream_response:
        text = chunk.text
        print(text, end="", flush=True)
        yield text  # Yielding for potential use in another function or storage


def describe_image(image_path):
    """Generate a description for an image using Gemini AI."""
    try:
        with open(image_path, "rb") as img_file:
            image_data = img_file.read()

        image = Image.open(io.BytesIO(image_data))
        img_response = model.generate_content(["Describe this image:", image])

        return img_response.text

    except FileNotFoundError:
        return "🚨 Image file not found! Please check the path."



# print("\n🔹 Streaming Response:\n")
#generate_streaming_response("Explain AI in simple words")

# image_path = r"C:\Users\ayadav3\Desktop\React\Scratch\MetaData\image\export_546011324\image_1.png"
# print("\n\n🔹 Generating Response for Image...\n")
# print(describe_image(image_path))

# for text in generate_streaming_response("give me 500 words story?"):
#     print(text, end="", flush=True)

