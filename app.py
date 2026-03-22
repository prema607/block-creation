from flask import Flask, render_template, request
import hashlib
import datetime

app = Flask(__name__)


class Block:

    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.calculate_hash()

    def calculate_hash(self):

        text = (
            str(self.index)
            + str(self.timestamp)
            + str(self.data)
            + str(self.previous_hash)
            + str(self.nonce)
        )

        return hashlib.sha256(text.encode()).hexdigest()

    def mine_block(self, difficulty):

        target = "0" * difficulty

        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()


class Blockchain:

    def __init__(self):
        self.chain = [self.create_genesis_block()]
        self.difficulty = 3

    def create_genesis_block(self):

        block = Block(0, datetime.datetime.now(), "Genesis Block", "0")
        block.mine_block(self.difficulty)

        return block

    def add_block(self, data=""):

        previous_block = self.chain[-1]

        new_block = Block(
            len(self.chain),
            datetime.datetime.now(),
            data,
            previous_block.hash
        )

        new_block.mine_block(self.difficulty)

        self.chain.append(new_block)

    def update_block(self, index, new_data):

        if index == 0:
            return

        self.chain[index].data = new_data
        self.chain[index].nonce = 0
        self.chain[index].hash = self.chain[index].calculate_hash()

        self.chain[index].mine_block(self.difficulty)

        for i in range(index + 1, len(self.chain)):

            self.chain[i].previous_hash = self.chain[i-1].hash
            self.chain[i].nonce = 0
            self.chain[i].hash = self.chain[i].calculate_hash()

            self.chain[i].mine_block(self.difficulty)


blockchain = Blockchain()

# create 5 blocks initially (empty data)

for i in range(1, 6):
    blockchain.add_block("")


@app.route("/", methods=["GET", "POST"])
def index():

    if request.method == "POST":

        block_index = int(request.form["index"])
        new_data = request.form["data"]

        blockchain.update_block(block_index, new_data)

    return render_template("index.html", chain=blockchain.chain)


if __name__ == "__main__":
    app.run(debug=True)