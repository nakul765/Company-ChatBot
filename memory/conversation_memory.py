
class ConversationMemory:

    def __init__(self, max_messages=10):

        self.max_messages = max_messages
        self.history = []


    def add_message(self, role, content):

        self.history.append({
            "role": role,
            "content": content
        })

        self.history = self.history[-self.max_messages:]


    def get_history(self):

        return self.history


    def clear_memory(self):

        self.history = []


    def get_message_count(self):

        return len(self.history)
