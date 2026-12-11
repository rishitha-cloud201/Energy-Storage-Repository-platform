* Two-hour reference case; expected objective 450 USD.
Set t /h1*h2/;
Parameter price(t) /h1 10, h2 100/;
Positive Variables c(t), d(t), e(t);
Binary Variable mode(t);
Variable profit;
Equations balance(t), chargeLimit(t), dischargeLimit(t), terminal, objective;
balance(t).. e(t) =e= e(t-1) + c(t) - d(t);
chargeLimit(t).. c(t) =l= 5*mode(t);
dischargeLimit(t).. d(t) =l= 5*(1-mode(t));
terminal.. e('h2') =e= 0;
objective.. profit =e= sum(t, price(t)*(d(t)-c(t)));
e.up(t)=10;
Model dispatch /all/;
Solve dispatch using mip maximizing profit;
Display profit.l, c.l, d.l, e.l;
