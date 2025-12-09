# This is a sample Python script.
import base64
import binascii
import datetime
import hashlib
import json
import socket
import threading
import time
from gettext import translation
from pyexpat.errors import messages
from ecdsa import SigningKey, SECP256k1, VerifyingKey


# Press ⌃R to execute it or replace it with your code.
# Press Double ⇧ to search everywhere for classes, files, tool windows, actions, and settings.


class Block:
    def __init__(self, translations, previous_hash):
        self.transactions = translations
        # self.data = data
        self.previous_hash = previous_hash
        self.timestamp = datetime.datetime.now().strftime("%m/%d/%Y %I:%M:%S %p")
        self.nonce = None
        self.hash = None
        # message=hashlib.sha256()
        # message.update(str(self.previous_hash).encode('utf-8'))
        # message.update(str(self.data).encode('utf-8'))
        # message.update(str(self.timestamp).encode('utf-8'))
        # self.hash = message.hexdigest()

class Blockchain:
    def __init__(self):
        self.blocks = []

    def add_block(self, block):
        self.blocks.append(block)

class ProofOfWork:
    def __init__(self, block,miner,difficulty=5):
        self.block = block
        self.difficulty = difficulty
        self.miner = miner
        self.amount = 1

    def mine(self):
        i=0
        prefix='0'*self.difficulty

        t = Transaction(sender="", receiver=self.miner.address, amount=self.amount)
        sig = self.miner.sign(json.dumps(t,cls=TransactionEncoder))
        t.set_signature(sig,self.miner.public_key)
        self.block.transactions.append(t)
        while True:
            message=hashlib.sha256()
            message.update(str(self.block.previous_hash).encode('utf-8'))
            # message.update(str(self.block.data).encode('utf-8'))
            message.update(str(self.block.timestamp).encode('utf-8'))
            message.update(str(i).encode('utf-8'))
            digest = message.hexdigest()
            if digest.startswith(prefix):
                self.block.nonce=i
                self.block.hash=digest
                return self.block
            i+=1
    def validate(self):
        message = hashlib.sha256()
        message.update(str(self.block.previous_hash).encode('utf-8'))
        # message.update(str(self.block.data).encode('utf-8'))
        message.update(str(self.block.timestamp).encode('utf-8'))
        message.update(str(self.block.nonce).encode('utf-8'))
        digest = message.hexdigest()

        prefix='0'*self.difficulty
        return digest.startswith(prefix)

class Wallet:
    def __init__(self):
        self.private_key = SigningKey.generate(curve=SECP256k1)
        self.public_key = self.private_key.get_verifying_key()

    @property
    def address(self):
        h=hashlib.sha256(self.public_key.to_pem())
        return base64.b64encode(h.digest())

    @property
    def pubkey(self):
        return self.public_key.to_pem()

    def sign(self, message):
        h=hashlib.sha256(message.encode('utf-8'))
        return binascii.hexlify(self.private_key.sign(h.digest()))

class Transaction:
    def __init__(self,sender,receiver,amount):
        if isinstance(sender,bytes):
            sender=sender.decode('utf-8')
        self.sender=sender
        if isinstance(receiver,bytes):
            receiver=receiver.decode('utf-8')
        self.receiver=receiver
        self.amount=amount

    def set_signature(self,signature,public_key):
        self.signature=signature
        self.public_key=public_key

    def __repr__(self):
        if self.sender:
            s="%s send %d b to %s"%(self.sender,self.amount,self.receiver)
        else:
            s="%s miner got %d b"%(self.receiver,self.amount)
        return s
class TransactionEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Transaction):
            return obj.__dict__
        else:
            return json.JSONEncoder.default(self, obj)

Node_List=[]
class Node(threading.Thread):
    def __init__(self,name,port,host="localhost"):
        threading.Thread.__init__(self,name=name)
        self.port=port
        self.host=host
        self.name=name
        self.wallet=Wallet()
        self.blockchain=Blockchain()

    def run(self):
        self.init_blockchain()
        sock=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind((self.host,self.port))
        Node_List.append({"name":self.name,"port":self.port,"host":self.host})
        sock.listen(10)
        print("Listening on %s:%d"%(self.host,self.port))
        while True:
            conn,addr=sock.accept()
            try:
                self.handle_request(conn)
            except Exception as e:
                print(e)
            conn.close()
def verify_signature(message, signature,public_key):
    verifier=VerifyingKey.from_pem(public_key)
    h=hashlib.sha256(message.encode('utf-8'))
    return verifier.verify(binascii.unhexlify(signature), h.digest())

def get_balance(user):
    balance=0
    for block in blockchain.blocks:
        for transaction in block.transactions:
            if transaction.sender == user.address.decode():
                balance-=transaction.amount
            elif transaction.receiver == user.address.decode():
                balance+=transaction.amount
    return balance



blockchain=Blockchain()
alice=Wallet()
tom=Wallet()
bob=Wallet()
print("alice: %d" % get_balance(alice))
print("bob: %d" % get_balance(bob))
print("tom: %d" % get_balance(tom))
newblock=Block(translations=[],previous_hash="")
w1=ProofOfWork(newblock,alice)
genesis_block=w1.mine()
blockchain.add_block(genesis_block)
print("alice: %d" % get_balance(alice))


transaction=Transaction(sender=alice.address,receiver=tom.address,amount=0.3)
sig=(alice.sign(str(transaction)))
transaction.set_signature(sig,alice.pubkey)

if verify_signature(str(transaction),transaction.signature,transaction.public_key):
    newblock2 = Block(translations=[transaction], previous_hash="")
    w2 = ProofOfWork(newblock2, bob)
    block2 = w2.mine()
    blockchain.add_block(block2)

print("alice: %f" % get_balance(alice))
print("bob: %f" % get_balance(bob))
print("tom: %f" % get_balance(tom))

# w=Wallet()
# print(w.address)
# print(w.pubkey)
# print(w.sign("aaaa"))
# print(verify_signature("aaaa",w.sign("aaaa"),w.pubkey))
#
#
# pre_genesis_block = Block(data="The first block", previous_hash="")
# blockchain = Blockchain()
# work1=ProofOfWork(pre_genesis_block)
# genesis_block = work1.mine()
# blockchain.add_block(genesis_block)
#
# pre_new_block = Block(data="A transit 1B to B", previous_hash=genesis_block.hash)
# work2 = ProofOfWork(pre_new_block)
# new_block = work2.mine()
# blockchain.add_block(new_block)
#
# pre_new_block1=Block(data="A transit 2B to C", previous_hash=new_block.hash)
# work3 = ProofOfWork(pre_new_block1)
# new_block1 = work3.mine()
# blockchain.add_block(new_block1)
#
# for block in blockchain.blocks:
#     print("Pre Hash:",block.previous_hash)
#     print("Data:",block.data)
#     print("Hash:",block.hash)
#     print("Timestamp:",block.timestamp)
#     print("Nonce:",block.nonce)

