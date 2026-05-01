import ast
import operator
import tkinter as tk
from tkinter import scrolledtext


class SafeCalculator:
    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    @classmethod
    def evaluate(cls, expression):
        tree = ast.parse(expression, mode="eval")
        return cls._eval_node(tree.body)

    @classmethod
    def _eval_node(cls, node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in cls.OPERATORS:
            left = cls._eval_node(node.left)
            right = cls._eval_node(node.right)
            return cls.OPERATORS[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and type(node.op) in cls.OPERATORS:
            operand = cls._eval_node(node.operand)
            return cls.OPERATORS[type(node.op)](operand)

        raise ValueError("Unsupported expression")


class AIAgentGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI-Calculator")
        self.root.geometry("720x520")
        self.root.minsize(560, 420)

        self._build_ui()

    def _build_ui(self):
        container = tk.Frame(self.root, padx=12, pady=12)
        container.pack(fill=tk.BOTH, expand=True)

        title = tk.Label(container, text="AI-Calculator", font=("Segoe UI", 18, "bold"))
        title.pack(anchor="w")

        self.chat_log = scrolledtext.ScrolledText(
            container,
            wrap=tk.WORD,
            height=18,
            state=tk.DISABLED,
            font=("Segoe UI", 10),
        )
        self.chat_log.pack(fill=tk.BOTH, expand=True, pady=(12, 8))

        input_row = tk.Frame(container)
        input_row.pack(fill=tk.X)

        self.user_input = tk.Entry(input_row, font=("Segoe UI", 10))
        self.user_input.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.user_input.bind("<Return>", lambda _event: self.send_message())

        send_button = tk.Button(input_row, text="Send", command=self.send_message)
        send_button.pack(side=tk.LEFT, padx=(8, 0))

        clear_button = tk.Button(container, text="Clear", command=self.clear_chat)
        clear_button.pack(anchor="e", pady=(8, 0))

        self._append_message("Agent", "Hello. Type a message and press Send.")

    def send_message(self):
        message = self.user_input.get().strip()
        if not message:
            return

        self.user_input.delete(0, tk.END)
        self._append_message("You", message)
        self._append_message("Agent", self.generate_response(message))

    def generate_response(self, message):
        try:
            result = SafeCalculator.evaluate(message)
        except Exception:
            return f"I received: {message}"

        if isinstance(result, float) and result.is_integer():
            result = int(result)

        return str(result)

    def clear_chat(self):
        self.chat_log.configure(state=tk.NORMAL)
        self.chat_log.delete("1.0", tk.END)
        self.chat_log.configure(state=tk.DISABLED)

    def _append_message(self, sender, message):
        self.chat_log.configure(state=tk.NORMAL)
        self.chat_log.insert(tk.END, f"{sender}: {message}\n\n")
        self.chat_log.configure(state=tk.DISABLED)
        self.chat_log.see(tk.END)


def main():
    root = tk.Tk()
    app = AIAgentGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

