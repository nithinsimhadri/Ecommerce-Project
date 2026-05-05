from itsdangerous import URLSafeTimedSerializer
salt='otpverify'
def entoken(data):
    serializer=URLSafeTimedSerializer('code@2018')
    return serializer.dumps(data,salt=salt)
def detoken(data):
    serializer=URLSafeTimedSerializer('code@2018')
    return serializer.loads(data,salt=salt)
