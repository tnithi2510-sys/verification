from flask import Flask, request, redirect, session
import json, os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)
app.secret_key = "secret123"

DATA_FILE = "data.json"
USER_FILE = "users.json"

def load(file):
    if not os.path.exists(file):
        return {}
    try:
        return json.load(open(file))
    except:
        return {}

def save(file, data):
    json.dump(data, open(file, "w"), indent=4)

products = load(DATA_FILE)
users = load(USER_FILE)

def similarity(a, b):
    tfidf = TfidfVectorizer()
    v = tfidf.fit_transform([a, b])
    return cosine_similarity(v)[0][1]

# COMMON STYLE
STYLE = """
<link href="https://fonts.googleapis.com/css2?family=Poppins&display=swap" rel="stylesheet">
<style>
body {
    font-family: 'Poppins';
    margin:0;
    background: linear-gradient(135deg,#667eea,#764ba2);
    color:white;
    text-align:center;
}
.container {
    background: rgba(255,255,255,0.15);
    backdrop-filter: blur(10px);
    padding:30px;
    margin:50px auto;
    width:90%;
    max-width:500px;
    border-radius:20px;
    box-shadow:0 10px 25px rgba(0,0,0,0.3);
}
input, select {
    padding:10px;
    margin:8px;
    width:80%;
    border:none;
    border-radius:8px;
}
button {
    padding:10px 20px;
    margin:8px;
    border:none;
    border-radius:10px;
    cursor:pointer;
    font-weight:bold;
    transition:0.3s;
}
button:hover {
    transform:scale(1.1);
}
.btn-blue {background:#3498db;color:white;}
.btn-green {background:#2ecc71;color:white;}
.btn-purple {background:#9b59b6;color:white;}
.btn-orange {background:#e67e22;color:white;}
.btn-red {background:#e74c3c;color:white;}
.grid {
    display:grid;
    grid-template-columns:repeat(auto-fill,minmax(280px,1fr));
    gap:20px;
    padding:20px;
}
.card {
    background:white;
    color:black;
    border-radius:15px;
    padding:15px;
    height:420px;
    display:flex;
    flex-direction:column;
    justify-content:space-between;
    box-shadow:0 5px 15px rgba(0,0,0,0.3);
    transition:0.3s;
}
.card:hover { transform:scale(1.05); }
img {
    width:100%;
    height:150px;
    object-fit:cover;
    border-radius:10px;
}
ul {
    height:80px;
    overflow:auto;
    text-align:left;
}
</style>
"""

# LOGIN
@app.route("/", methods=["GET","POST"])
def login():
    msg=""
    if request.method=="POST":
        if request.form["action"]=="register":
            users[request.form["username"]]={"password":request.form["password"],"role":request.form["role"]}
            save(USER_FILE,users)
            msg="Registered!"
        else:
            u=request.form["username"]
            p=request.form["password"]
            if u in users and users[u]["password"]==p:
                session["user"]=u
                session["role"]=users[u]["role"]
                return redirect("/home")
            else:
                msg="Invalid Login"

    return STYLE + f"""
    <div class="container">
    <h1>🛒 Smart Review</h1>
    <form method="POST">
    <input name="username" placeholder="Username"><br>
    <input type="password" name="password" placeholder="Password"><br>

    <select name="role">
    <option>seller</option>
    <option>customer</option>
    </select><br>

    <button name="action" value="login" class="btn-blue">Login</button>
    <button name="action" value="register" class="btn-green">Register</button>
    </form>
    <h3>{msg}</h3>
    </div>
    """

# HOME
@app.route("/home")
def home():
    return STYLE + f"""
    <div class="container">
    <h1>Welcome {session.get('user')}</h1>

    {"<button class='btn-green' onclick=\"location.href='/seller'\">Seller</button>" if session.get("role")=="seller" else ""}
    {"<button class='btn-blue' onclick=\"location.href='/customer'\">Products</button>" if session.get("role")=="customer" else ""}
    {"<button class='btn-purple' onclick=\"location.href='/check'\">Check Review</button>" if session.get("role")=="customer" else ""}

    <br>
    <button class="btn-red" onclick="location.href='/logout'">Logout</button>
    </div>
    """

# SELLER
@app.route("/seller", methods=["GET","POST"])
def seller():
    msg=""
    if request.method=="POST":
        products[request.form["product"]]={
            "rating":float(request.form["rating"]),
            "desc":request.form["desc"],
            "reviews":[]
        }
        save(DATA_FILE,products)
        msg="Product Added!"

    return STYLE + f"""
    <div class="container">
    <h2>Seller Portal</h2>
    <form method="POST">
    <input name="product" placeholder="Product"><br>
    <input name="rating" placeholder="Rating"><br>
    <input name="desc" placeholder="Description"><br>
    <button class="btn-green">Add Product</button>
    </form>
    <h3>{msg}</h3>
    <button class="btn-orange" onclick="location.href='/home'">Back</button>
    </div>
    """

# CUSTOMER
@app.route("/customer", methods=["GET","POST"])
def customer():
    msg=""
    search=request.args.get("search","").lower()

    if request.method=="POST":
        p=request.form["product"]
        products[p]["reviews"].append({
            "text":request.form["review"],
            "rating":float(request.form["rating"])
        })
        save(DATA_FILE,products)
        msg="Review Added!"

    cards=""
    for p,data in products.items():
        if search and search not in p.lower():
            continue

        reviews_html=""
        ratings=[]
        for r in data["reviews"]:
            reviews_html+=f"<li>{r['text']} ⭐{r['rating']}</li>"
            ratings.append(r["rating"])

        avg=round(sum(ratings)/len(ratings),2) if ratings else 0

        cards+=f"""
        <div class="card">
        <img src="https://via.placeholder.com/250">
        <h3>{p}</h3>
        <p>⭐ {data['rating']} | Avg {avg}</p>
        <ul>{reviews_html}</ul>
        </div>
        """

    options="".join([f"<option>{p}</option>" for p in products])

    return STYLE + f"""
    <h1>Products</h1>

    <form method="GET">
    <input name="search" placeholder="Search">
    <button class="btn-blue">Search</button>
    </form>

    <form method="POST">
    <select name="product">{options}</select><br>
    <input name="rating" placeholder="Rating"><br>
    <input name="review" placeholder="Review"><br>
    <button class="btn-green">Add Review</button>
    </form>

    <h3>{msg}</h3>

    <div class="grid">{cards}</div>

    <button class="btn-orange" onclick="location.href='/home'">Back</button>
    """

# CHECK
@app.route("/check", methods=["GET","POST"])
def check():
    msg=""
    if request.method=="POST":
        p=request.form["product"]
        review=request.form["review"]
        rating=float(request.form["rating"])

        prod=products[p]
        sim=similarity(prod["desc"],review)
        diff=abs(prod["rating"]-rating)

        msg="Fake Review" if sim<0.2 and diff>2 else "Genuine Review"

    options="".join([f"<option>{p}</option>" for p in products])

    return STYLE + f"""
    <div class="container">
    <h2>Check Review</h2>
    <form method="POST">
    <select name="product">{options}</select><br>
    <input name="rating"><br>
    <input name="review"><br>
    <button class="btn-purple">Check</button>
    </form>
    <h3>{msg}</h3>
    <button class="btn-orange" onclick="location.href='/home'">Back</button>
    </div>
    """

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)