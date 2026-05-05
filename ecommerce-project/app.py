from flask import Flask,request,render_template,redirect,url_for,flash,session,Response
from flask_session import Session
from otp import genotp
from stoken import entoken,detoken
from cmail import sendmail
import bcrypt
import os
import razorpay
import pdfkit
import re
from mysql.connector import (connection)
mydb=connection.MySQLConnection(user='root',host='localhost',password='Admin',db='ecommy')
app=Flask(__name__)
client=razorpay.Client(auth=('rzp_test_R9rdf8ejJ5iMeL','AWGI4TLwOmoE7jhAvzv98OzN'))
app.config['SESSION_TYPE']='filesystem'
config=pdfkit.configuration(wkhtmltopdf=r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe')
app.secret_key=b'\x08\xc7\xbd\x8ef'
Session(app)
@app.route('/')
def index():
    return render_template('welcome.html')
@app.route('/home')
def home():
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select  bin_to_uuid(itemid),itemname,description,category,price,quantity,added_by,imagename from items')
        items_data=cursor.fetchall()
    except Exception as e:
        print(e)
        flash('coulsnot fetch itemsdata')
        return redirect(url_for('home'))
    else:
        return render_template('index.html',items_data=items_data)
@app.route('/admincreate',methods=['GET','POST'])
def admincreate():
    if request.method=='POST':
        adminname=request.form['username']
        adminemail=request.form['email']
        adminpassword=request.form['password']
        adminaddress=request.form['address']
        adminagree=request.form['agree']
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(*) from admindata where adminemail=%s',[adminemail])
            count_email=cursor.fetchone() #(0,)
        except Exception as e:
            print(e)
            flash('couldnot fetch data')
            return redirect(url_for('admincreate'))
        else:
            if count_email[0]==0:
                gotp=genotp()
                admindata={'adminname':adminname,'adminemail':adminemail,'adminpassword':adminpassword,'adminaddress':adminaddress,'adminagree':adminagree,'adminotp':gotp}
                subject='OTP for Ecommerce admin Verification'
                body=f'Use the given otp {gotp}'
                sendmail(to=adminemail,subject=subject,body=body)
                flash(f'OTP has been sent to given mail {adminemail}')
                return redirect(url_for('otpverify',endata=entoken(data=admindata)))
            elif count_email[0]==1:
                flash('Email already existed')
                return redirect(url_for('admincreate'))
            else:
                flash('couldnot fetch admindata')
    return render_template('admincreate.html')
@app.route('/otpverify/<endata>',methods=['GET','POST'])
def otpverify(endata):
    try:
        dedata=detoken(endata)
    except Exception as e:
        print(e)
        flash('page couldnot fetch')
        return redirect(url_for('admincreate'))
    else:
        if request.method=='POST':
            Givenotp=request.form['otp']
            if Givenotp==dedata['adminotp']:
                password=dedata['adminpassword'].encode('utf-8') #converting plaintext to bytes
                hashed_password=bcrypt.hashpw(password,bcrypt.gensalt()) #generating hash password
                print(hashed_password)
                try:
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('insert into admindata(adminemail,adminname,password,address,agree) values(%s,%s,%s,%s,%s)',[dedata['adminemail'],dedata['adminname'],hashed_password,dedata['adminaddress'],dedata['adminagree']])
                    mydb.commit()
                except Exception as e:
                    print(e)
                    flash('Couldnot store data')
                    return redirect(url_for('admincreate'))
                else:
                    flash('Details registered successfully')
                    return redirect(url_for('adminlogin'))
                
            else:
                flash('OTP was wrong')
        return render_template('adminotp.html')
@app.route('/adminlogin',methods=['GET','POST'])
def adminlogin():
    if not session.get('admin'):
        if request.method=='POST':
            admin_login_email=request.form['email']
            admin_login_password=request.form['password']
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select count(*) from admindata where adminemail=%s',[admin_login_email])
                email_count=cursor.fetchone()
            except Exception as e:
                print(e)
                flash('Could not fetch data')
                return redirect(url_for('adminlogin'))
            else:
                if email_count[0]==1:
                    try:
                        cursor.execute('select password from admindata where adminemail=%s',[admin_login_email])
                        stored_password=cursor.fetchone()
                        if bcrypt.checkpw(admin_login_password.encode('utf-8'),stored_password[0]):
                            session['admin']=admin_login_email
                            return redirect(url_for('admindashboard'))
                            
                        else:
                            flash('password wrong')
                            return redirect(url_for('adminlogin'))
                    except Exception as e:
                        print(e)
                        flash('Could not find login details')
                        return redirect(url_for('adminlogin'))
                else:
                    flash('Email not found')
                    return redirect(url_for('adminlogin'))
        return render_template('adminlogin.html')
    else:
        return redirect(url_for('admindashboard'))


   
@app.route('/admindashboard')
def admindashboard():
    if session.get('admin'):
        return render_template('adminpanel.html')
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/additem',methods=['GET','POST'])
def additem():
    if session.get('admin'):
        if request.method=='POST':
            itemname=request.form['title']
            itemdescription=request.form['Description']
            itemprice=request.form['price']
            itemquantity=request.form['quantity']
            itemcategory=request.form['category']
            itemimage=request.files['file']
            print(itemimage)
            print(itemimage.filename)
            imgname=genotp()+'.'+itemimage.filename.split('.')[-1]
            filepath=os.path.abspath(__file__)
            print(filepath)
            drname=os.path.dirname(filepath)
            print(drname)
            static_path=os.path.join(drname,'static')
            print(static_path)
            itemimage.save(os.path.join(static_path,imgname))
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('insert into items(itemid,itemname,description,category,price,quantity,added_by,imagename) values(uuid_to_bin(uuid()),%s,%s,%s,%s,%s,%s,%s)',[itemname,itemdescription,itemcategory,itemprice,itemquantity,session.get('admin'),imgname])
                mydb.commit()
            except Exception as e:
                print(e)
                flash('couldnot store item details')
                return redirect(url_for('additem'))
            else:
                flash('item stored successfully')
                return redirect(url_for('additem'))

        return render_template('additem.html')
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/viewallitems')
def viewallitems():
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(itemid),itemname,description,category,price,quantity,added_by,imagename from items where added_by=%s',[session.get('admin')])
            itemsdata=cursor.fetchall()
            return render_template('viewall_items.html',itemsdata=itemsdata)
        except Exception as e:
                print(e)
                flash('couldnot fetch item details')
                return redirect(url_for('adminpanel'))
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/deleteitem/<itemid>')
def deleteitem(itemid):
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(itemid),itemname,description,category,price,quantity,added_by,imagename from items where itemid=uuid_to_bin(%s) and added_by=%s',[itemid,session.get('admin')])
            item_data=cursor.fetchone()
            if item_data:
                filepath=os.path.abspath(__file__)
                print(filepath)
                drname=os.path.dirname(filepath)
                print(drname)
                static_path=os.path.join(drname,'static')
                print(static_path)
                os.remove(os.path.join(static_path,item_data[7]))
                cursor.execute('delete from items  where itemid=uuid_to_bin(%s) and added_by=%s',[itemid,session.get('admin')])
                mydb.commit()
                flash('item deleted successfully')
                return redirect(url_for('viewallitems'))
            else:
                flash('couldnot fetch item details')
                return redirect(url_for('viewallitems'))
        except Exception as e:
                print(e)
                flash('couldnot delete item details')
                return redirect(url_for('admindashboard'))
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))        
@app.route('/viewitem/<itemid>')
def viewitem(itemid):
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(itemid),itemname,description,category,price,quantity,added_by,imagename from items where itemid=uuid_to_bin(%s) and added_by=%s',[itemid,session.get('admin')])
            item_data=cursor.fetchone()
            return render_template('view_item.html',item_data=item_data)
        except Exception as e:
                print(e)
                flash('couldnot fetch item details')
                return redirect(url_for('admindashboard'))
        
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/updateitem/<itemid>',methods=['GET','POST'])
def updateitem(itemid):
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(itemid),itemname,description,category,price,quantity,added_by,imagename from items where itemid=uuid_to_bin(%s) and added_by=%s',[itemid,session.get('admin')])
            item_data=cursor.fetchone()
        except Exception as e:
                print(e)
                flash('couldnot fetch item details')
                return redirect(url_for('admindashboard'))
        else:
            if request.method=='POST':
                title=request.form['title']
                description=request.form['Description']
                quantity=request.form['quantity']
                price=request.form['price']
                category=request.form['category']
                print(category)
                imgfile=request.files['file']
                print(imgfile)
                if imgfile.filename=='':
                    filename=item_data[7]
                else:
                    filename=genotp()+'.'+imgfile.filename.split('.')[-1]
                    filepath=os.path.abspath(__file__)
                    print(filepath)
                    drname=os.path.dirname(filepath)
                    print(drname)
                    static_path=os.path.join(drname,'static')
                    print(static_path)
                    imgfile.save(os.path.join(static_path,filename))
                    os.remove(os.path.join(static_path,item_data[7]))
                try:
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('update items set itemname=%s,description=%s,category=%s,price=%s,quantity=%s,imagename=%s where itemid=uuid_to_bin(%s) and added_by=%s',[title,description,category,price,quantity,filename,itemid,session.get('admin')])
                    mydb.commit()
                    return redirect(url_for('viewitem',itemid=itemid))
                except Exception as e:
                    print(e)
                    flash('couldnot update item details')
                    return redirect(url_for('viewallitems'))



            return render_template('update_item.html',item_data=item_data)

    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/adminprofileupdate',methods=['GET','POST'])
def adminprofileupdate():
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select adminname,address,dp from admindata where adminemail=%s',[session.get('admin')])
            admindetails=cursor.fetchone()
        except Exception as e:
            print(e)
            flash('could not fetch admindetails')
            return redirect(url_for('admindashboard'))
        else:
            if request.method=='POST':
                adminusername=request.form['adminname']
                address=request.form['address']
                profilepic=request.files['file']
                imagename=profilepic.filename
                if imagename=='':
                    
                    imagename=admindetails[2]
                else:
                    imagename=genotp()+'.'+imagename.split('.')[-1]
                    filepath=os.path.abspath(__file__)
                    print(filepath)
                    drname=os.path.dirname(filepath)
                    print(drname)
                    static_path=os.path.join(drname,'static')
                    print(static_path)
                    profilepic.save(os.path.join(static_path,imagename))
                    if admindetails[2]:
                        os.remove(os.path.join(static_path,admindetails[2]))
                cursor.execute('update admindata set adminname=%s,address=%s,dp=%s where adminemail=%s',[adminusername,address,imagename,session.get('admin')])
                mydb.commit()
                cursor.close()
                flash('profile updated successfully')
                return redirect(url_for('adminprofileupdate'))
            return render_template('adminupdate.html',admindetails=admindetails)
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/adminlogout')
def adminlogout():
    if session.get('admin'):
        session.pop('admin')
        return redirect(url_for('adminlogin'))
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/userlogout')
def userlogout():
    if session.get('user'):
        session.pop('user')
        return redirect(url_for('userlogin'))
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/usercreate',methods=['GET','POST'])
def usercreate():
    if request.method=='POST':
        username=request.form['name']
        useremail=request.form['email']
        userpassword=request.form['password']
        useraddress=request.form['address']
        usergender=request.form['usergender']
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(*) from users where useremail=%s',[useremail])
            count_email=cursor.fetchone() #(0,)
        except Exception as e:
            print(e)
            flash('couldnot fetch data')
            return redirect(url_for('usercreate'))
        else:
            if count_email[0]==0:
                gotp=genotp()
                userdata={'username':username,'useremail':useremail,'userpassword':userpassword,'useraddress':useraddress,'usergender':usergender,'userotp':gotp}
                subject='OTP for Ecommerce user Verification'
                body=f'Use the given otp {gotp}'
                sendmail(to=useremail,subject=subject,body=body)
                flash(f'OTP has been sent to given mail {useremail}')
                return redirect(url_for('userotpverify',endata=entoken(data=userdata)))
            elif count_email[0]==1:
                flash('Email already existed')
                return redirect(url_for('usercreate'))
            else:
                flash('couldnot fetch userdata')
    return render_template('usersignup.html')
@app.route('/userotpverify/<endata>',methods=['GET','POST'])
def userotpverify(endata):
    try:
        dedata=detoken(endata)
    except Exception as e:
        print(e)
        flash('page couldnot fetch')
        return redirect(url_for('usercreate'))
    else:
        if request.method=='POST':
            Givenotp=request.form['otp']
            if Givenotp==dedata['userotp']:
                password=dedata['userpassword'].encode('utf-8') #converting plaintext to bytes
                hashed_password=bcrypt.hashpw(password,bcrypt.gensalt()) #generating hash password
                print(hashed_password)
                try:
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('insert into users(userid,useremail,username,password,address,gender) values(uuid_to_bin(uuid()),%s,%s,%s,%s,%s)',[dedata['useremail'],dedata['username'],hashed_password,dedata['useraddress'],dedata['usergender']])
                    mydb.commit()
                except Exception as e:
                    print(e)
                    flash('Couldnot store data')
                    return redirect(url_for('usercreate'))
                else:
                    flash('Details registered successfully')
                    return redirect(url_for('userlogin'))
                
            else:
                flash('OTP was wrong')
        return render_template('userotp.html')
@app.route('/userlogin',methods=['GET','POST'])
def userlogin():
    if not session.get('user'):
        if request.method=='POST':
            user_login_email=request.form['email']
            user_login_password=request.form['password']
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select count(*) from users where useremail=%s',[user_login_email])
                email_count=cursor.fetchone()
            except Exception as e:
                print(e)
                flash('Could not fetch data')
                return redirect(url_for('userlogin'))
            else:
                if email_count[0]==1:
                    try:
                        cursor.execute('select password from users where useremail=%s',[user_login_email])
                        stored_password=cursor.fetchone()
                        if bcrypt.checkpw(user_login_password.encode('utf-8'),stored_password[0]):
                            session['user']=user_login_email
                            if not session.get(user_login_email):
                                session[user_login_email]={}
                            return redirect(url_for('home'))
                            
                        else:
                            flash('password wrong')
                            return redirect(url_for('userlogin'))
                    except Exception as e:
                        print(e)
                        flash('Could not find login details')
                        return redirect(url_for('userlogin'))
                else:
                    flash('Email not found')
                    return redirect(url_for('userlogin'))
        return render_template('userlogin.html')
    else:
        return redirect(url_for('home'))
@app.route('/addcart/<itemid>')
def addcart(itemid):
    if session.get('user'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(itemid),itemname,description,category,price,quantity,imagename from items where itemid=uuid_to_bin(%s)',[itemid])
            item_data=cursor.fetchone()
        except Exception as e:
            print(e)
            flash('could not fetch item data')
            return redirect(url_for('home'))
        else:
            print(session)
            if itemid not in session.get(session['user']):
                session[session.get('user')][itemid]=[item_data[1],item_data[2],item_data[4],1,item_data[6]]
                session.modified=True
                print(session)
                flash('item added to cart')
                return redirect(url_for('home'))
            else:
                print(session[session.get('user')][itemid])
                session[session.get('user')][itemid][3]+=1
                session.modified=True
                print(session[session.get('user')][itemid])
                return redirect(url_for('home'))
    else:
        flash('pls login to add cart')
        return redirect(url_for('home'))
@app.route('/viewcart')
def viewcart():
    if session.get('user'):
        items=session[session.get('user')]
        print(items)
        if items:
            return render_template('cart.html',items=items)
        else:
            flash('No items found in cart')
            return render_template('cart.html')
    else:
        flash('pls login to viewcart')
        return redirect(url_for('home'))
@app.route('/removecart/<itemid>')
def removecart(itemid):
    if session.get('user'):
        session[session.get('user')].pop(itemid)
        session.modified=True
        flash(f'{itemid} removed from cart')
        return redirect(url_for('viewcart'))
    else:
        flash('pls login first')
        return redirect(url_for('home'))
@app.route('/category/<ctype>')
def category(ctype):
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),itemname,description,category,price,quantity,imagename from items where category=%s',[ctype])
        items_data=cursor.fetchall()
    except Exception as e:
        print(e)
        flash('could not fetch item data')
        return redirect(url_for('home'))
    else:
        return render_template('dashboard.html',items_data=items_data)
@app.route('/description/<itemid>')
def description(itemid):
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),itemname,description,category,price,quantity,imagename from items where itemid=uuid_to_bin(%s)',[itemid])
        desc_item=cursor.fetchone()
    except Exception as e:
        print(e)
        flash('could not fetch item data')
        return redirect(url_for('home'))
    else:
        return render_template('description.html',desc_item=desc_item)

@app.route('/addreviews/<itemid>',methods=['GET','POST'])
def addreviews(itemid):
    if session.get('user'):
        if request.method=='POST':
            title=request.form['title']
            reviewtext=request.form['review']
            rating=request.form['rate']
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select userid from users where useremail=%s',[session.get('user')])
                user_id=cursor.fetchone()
                if user_id:
                    cursor.execute('insert into reviews(title,reviewtext,rating,itemid,reviewby) values(%s,%s,%s,uuid_to_bin(%s),%s)',[title,reviewtext,rating,itemid,user_id[0]])
                    mydb.commit()
                    cursor.close()
                else:
                    flash('couldnot fetch user details')
                    return redirect(url_for('description',itemid=itemid))
            except Exception as e:
                print(e)
                flash('couldnot add review')
                return redirect(url_for('description',itemid=itemid))
            else:
                flash('review added successfully')
                return redirect(url_for('description',itemid=itemid))
        return render_template('review.html')
    else:
        flash('pls login first')
        return redirect(url_for('home'))


@app.route('/pay/<itemid>',methods=['GET','POST'])
def pay(itemid):
    if session.get('user'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(itemid),itemname,description,category,price,quantity,imagename from items where itemid=uuid_to_bin(%s)',[itemid])
            item_details=cursor.fetchone()
        except Exception as e:
            print(e)
            flash('could not fetch item data')
            return redirect(url_for('home'))
        else:
            try:
                if request.method=='POST':
                    qyt=int(request.form['qyt'])
                price = item_details[4]*100
                print(price)
                amount=int(price*qyt)
                print(amount)
                print(f'Creating payment for item:{item_details[0]},name:{item_details[1]},Amount:{amount}')
                order=client.order.create({
                    "amount":amount,
                    "currency":"INR",
                    "receipt":"receipt#1",
                    "payment_capture":"1"
                })
                print(f"order created:{order}")
                return render_template('pay.html',order=order,itemid=itemid,name=item_details[1],total_amount=amount,quantity=qyt)
            except Exception as e:
                print(f'could not create order:{e}')
                flash('could not process payment')
                return redirect(url_for('home'))
    else:
        flash('pls login first')
        return redirect(url_for('home'))



@app.route('/success',methods=['POST'])
def success():
    if session.get('user'):
        if request.method=='POST':
            payment_id=request.form['razorpay_payment_id']
            order_id=request.form['razorpay_order_id']
            order_signature=request.form['razorpay_signature']
            itemid=request.form['itemid']
            total_amount=request.form['total_price']
            print(total_amount)
            order_qyt=request.form['qyt']
            order_name=request.form['name']
            params_dict={
                'razorpay_payment_id':payment_id,
                'razorpay_order_id':order_id,
                'razorpay_signature':order_signature
            }
            try:
                client.utility.verify_payment_signature(params_dict)
            except razorpay.errors.SignatureVerificationError:
                return 'Payment verification failed',400
            else:
                try:
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('select userid from users where useremail=%s',[session.get('user')])
                    user_id=cursor.fetchone()
                    if user_id:
                        cursor.execute('insert into orders(orderid,order_name,total_amount,quantity,itemid,payment_by) values(%s,%s,%s,%s,uuid_to_bin(%s),%s)',
                        [order_id,order_name,total_amount,order_qyt,itemid,user_id[0]])
                        mydb.commit()
                        cursor.close()
                    else:
                        flash('user id not found')
                        return redirect(url_for('home'))
                except Exception as e:
                    print(e)
                    flash('Could not store order details')
                    return redirect(url_for('home'))
                else:
                    flash('order details stored successfully')
                    return redirect(url_for('myorders'))
    else:
        flash('Pls login to buy')
        return redirect(url_for('home'))


                

@app.route('/myorders')
def myorders():
    if session.get('user'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select userid from users where useremail=%s',[session.get('user')])
            user_id=cursor.fetchone()
            if user_id:
                cursor.execute('select * from orders where payment_by=%s',[user_id[0]])
                order_list=cursor.fetchall()
            else:
                flash('user id not found')
                return redirect(url_for('home'))
        except Exception as e:
            print(e)
            flash('could not fetch order list')
            return redirect(url_for('home'))
        else:
            return render_template('orders.html',order_list=order_list)
    else:
        flash('Pls login first')
        return redirect(url_for('userlogin'))
@app.route('/getinvoice/<ordid>.pdf')
def getinvoice(ordid):
    if session.get('user'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select * from users where useremail=%s',[session.get('user')])
            user_data=cursor.fetchone()
            if user_data:cursor.execute('select * from orders where orderid=%s and payment_by=%s',[ordid,user_data[0]])
            order_data=cursor.fetchone()
            html=render_template('bill.html',user_data=user_data,order_data=order_data)
            pdf=pdfkit.from_string(html,False,configuration=config)
            response=Response(pdf,content_type='application/pdf')
            response.headers['Content-Disposition']='inline; filename=invoice.pdf'
            return response
        except Exception as e:
            print(e)
            flash('could not fetch invoice')
            return redirect(url_for('home'))
@app.route('/search',methods=['GET','POST'])
def search():
    if session.get('user'):
        if request.method=='POST':
            sdata=request.form['search']
            strg=['a-zA-Z0-9']
            pattern=re.compile(f'^{strg}',re.IGNORECASE)
            print(pattern)
            if pattern.match(sdata):
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select bin_to_uuid(itemid),itemname,description,category,price,quantity,imagename from items where itemname like %s or category like %s',['%'+sdata+'%','%'+sdata+'%'])
                items_data=cursor.fetchall()
                if items_data:
                    return render_template('dashboard.html',items_data=items_data)
                else:
                    flash(f'{sdata} not found')
                    return redirect(url_for('dashboard'))
            else:
                flash('invalid search')
                return redirect(url_for('home'))

if __name__=='__main__':
    app.run(debug=True,use_reloader=True)