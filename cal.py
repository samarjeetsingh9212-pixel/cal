
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Smart Calculator",
    page_icon="🧮",
    layout="centered"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #101820, #243447);
    }

    .calculator {
        max-width: 400px;
        margin: auto;
    }

    .title {
        text-align: center;
        color: white;
        font-size: 35px;
        font-weight: bold;
    }

    .subtitle {
        text-align: center;
        color: #b0bec5;
        font-size: 15px;
    }

    div.stButton > button {
        width: 100%;
        height: 60px;
        border-radius: 12px;
        font-size: 23px;
        font-weight: bold;
        background-color: #263746;
        color: white;
        border: 1px solid #455a64;
    }

    div.stButton > button:hover {
        background-color: #00897b;
        color: white;
        border-color: #00bfa5;
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
if "display" not in st.session_state:
    st.session_state.display = "0"

if "history" not in st.session_state:
    st.session_state.history = []

if "new_input" not in st.session_state:
    st.session_state.new_input = True


# Button functions
def get_digit(digit):
    if st.session_state.new_input:
        st.session_state.display = str(digit)
        st.session_state.new_input = False
    else:
        if st.session_state.display == "0":
            st.session_state.display = str(digit)
        else:
            st.session_state.display += str(digit)


def get_operator(op):
    if st.session_state.display == "Error":
        return

    current = st.session_state.display

    if current and current[-1] in "+-*/":
        st.session_state.display = current[:-1] + op
    else:
        st.session_state.display += op

    st.session_state.new_input = False


def clear():
    st.session_state.display = "0"
    st.session_state.new_input = True


def delete():
    if st.session_state.display != "Error":
        st.session_state.display = st.session_state.display[:-1]

        if not st.session_state.display:
            st.session_state.display = "0"

    st.session_state.new_input = True


def add_decimal():
    if st.session_state.new_input:
        st.session_state.display = "0."
        st.session_state.new_input = False
        return

    current = st.session_state.display
    last_number = current.split(" ")[-1]

    if "." not in last_number:
        st.session_state.display += "."


def percentage():
    try:
        value = float(st.session_state.display)
        st.session_state.display = str(value / 100)
        st.session_state.new_input = True
    except ValueError:
        st.session_state.display = "Error"


# Safe arithmetic calculation
def calculate():
    import ast
    import operator

    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv
    }

    def evaluate(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in allowed_operators:
            left = evaluate(node.left)
            right = evaluate(node.right)

            return allowed_operators[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = evaluate(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value

        raise ValueError("Invalid expression")

    try:
        expression = st.session_state.display

        result = evaluate(ast.parse(expression, mode="eval").body)

        if isinstance(result, float):
            result = round(result, 8)

        st.session_state.history.insert(
            0, f"{expression} = {result}"
        )

        st.session_state.display = str(result)
        st.session_state.new_input = True

    except ZeroDivisionError:
        st.session_state.display = "Error: Division by zero"
        st.session_state.new_input = True

    except Exception:
        st.session_state.display = "Error"
        st.session_state.new_input = True


# Calculator interface
st.markdown('<div class="calculator">', unsafe_allow_html=True)

st.markdown(
    '<div class="title">🧮 Smart Calculator</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Simple • Fast • Powerful</div>',
    unsafe_allow_html=True
)

st.write("")

# Display
st.text_input(
    "Calculator Display",
    key="display",
    disabled=True,
    label_visibility="collapsed"
)

st.write("")

# Calculator buttons
buttons = [
    ["C", "DEL", "%", "/"],
    ["7", "8", "9", "*"],
    ["4", "5", "6", "-"],
    ["1", "2", "3", "+"],
    ["00", "0", ".", "="]
]

for row in buttons:
    cols = st.columns(4)

    for i, button in enumerate(row):
        with cols[i]:

            if st.button(button, key=f"btn_{button}_{buttons.index(row)}"):
                if button == "C":
                    clear()

                elif button == "DEL":
                    delete()

                elif button == "=":
                    calculate()

                elif button == "%":
                    percentage()

                elif button == ".":
                    add_decimal()

                elif button in ["+", "-", "*", "/"]:
                    get_operator(button)

                else:
                    get_digit(button)

                st.rerun()

st.write("")

# Calculation history
st.subheader("📜 Calculation History")

if st.session_state.history:

    for item in st.session_state.history[:10]:
        st.write("✓", item)

    if st.button("Clear History"):
        st.session_state.history = []
        st.rerun()

else:
    st.caption("No calculations yet.")

st.markdown('</div>', unsafe_allow_html=True)
