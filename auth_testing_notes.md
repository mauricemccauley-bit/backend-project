Auth testing notes

1) Database check for password hashing (flask shell)

user.email, user.password_hash
=> ('test@example.com', 'scrypt:32768:8:1$i3GRJCpT2JuEt6QS$655fd6914ce53481a72901d78892a4cb35fc025a95b692f322ce471d510190ad2223d7d79dfc409c39f1da2821e0e207f32d036bdde4cb28da1742a004255dde')