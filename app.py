from flask import Flask, request, redirect, url_for,session,flash,render_template
import sqlite3 

app=Flask(__name__)
app.secret_key="my_secret_key"


def createDB():
    conn=sqlite3.connect('bank.db')
    c=conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users(
              user_id TEXT PRIMARY KEY,
              password TEXT NOT NULL,
              balance REAL DEFAULT 0
              )''')
    c.execute("INSERT OR IGNORE INTO users VALUES ('user1','1234567',10000) ")
    c.execute("INSERT OR IGNORE INTO users VALUES ('user2','123456',10000) ")
    conn.commit()
    conn.close()


@app.route('/', methods=['GET','POST'])
def login():
    if request.method=='POST':
        user_id=request.form['user_id']
        password=request.form['password']
        conn=sqlite3.connect('bank.db')
        c=conn.cursor()
        c.execute("SELECT * FROM users WHERE user_id=? AND password=?",(user_id,password))
        user=c.fetchone()
        conn.close()
        if user:
            session['user_id']=user_id
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid Username or password!",'error')
    return render_template('login.html')


@app.route('/dashboard',methods=['GET','POST'])
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login')) 
    return render_template('dashboard.html',user_id=session['user_id'])


@app.route('/check_balance')
def check_balance():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id=session.get('user_id')
    conn=sqlite3.connect('bank.db')
    c=conn.cursor()
    c.execute("SELECT balance FROM users WHERE user_id=?",(user_id,))
    balance=c.fetchone()[0]
    conn.close()
    return render_template('balance.html',balance=balance)


@app.route('/deposit',methods=['GET','POST'])
def deposit():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method=='POST':
        amount=float(request.form['amount'])
        user_id=session['user_id']
        conn=sqlite3.connect('bank.db')
        c=conn.cursor()
        c.execute("UPDATE users SET balance = balance+? WHERE user_id=?",(amount,user_id))
        conn.commit()
        conn.close()
        flash(f"Deposited :₹ {amount}💸",'success')
        return redirect(url_for('deposit')) 
    return render_template('deposit.html')


@app.route('/withdraw',methods=['GET','POST'])
def withdraw():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method=='POST':
        amount=float(request.form['amount'])
        user_id=session['user_id']
        conn=sqlite3.connect('bank.db')
        c=conn.cursor()
        c.execute("SELECT balance FROM users WHERE user_id=?",(user_id,))
        balance=c.fetchone()[0]
        if amount<=balance:
            c.execute("UPDATE users SET balance = balance-? WHERE user_id = ?",(amount,user_id))
            conn.commit()
            conn.close()
            flash(f"Withdrawn : ₹ {amount}💸",'success')
            return redirect(url_for('withdraw'))
        else:
            conn.close()
            flash("Insufficient Balance!",'error')
    return render_template('withdraw.html')

        
@app.route('/transfer',methods=['GET','POST'])
def transfer():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method=='POST':
        to_user=request.form['receiver']
        amount=float(request.form['amount'])
        user_id=session['user_id']
        conn=sqlite3.connect('bank.db')
        c=conn.cursor()
        c.execute("SELECT balance FROM users WHERE user_id=?",(user_id,))
        balance=c.fetchone()[0]
        c.execute("SELECT user_id FROM users WHERE user_id=?",(to_user,))
        receiver=c.fetchone()
        if receiver and amount<=balance:
            c.execute("UPDATE users SET balance = balance + ? WHERE user_id=?",(amount,to_user))
            c.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?",(amount,user_id))
            conn.commit()
            conn.close()
            flash(f"Transferred ₹{amount} to {to_user}",'success')
            return redirect(url_for('transfer'))
        else:
            conn.close()
            if not receiver:
                flash("Recipient not found",'error')
            else:
                flash("Insufficient Balance!",'error')
    return render_template('transfer.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__=='__main__':
    createDB()
    app.run(debug=True)