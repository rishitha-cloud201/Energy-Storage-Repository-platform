* Reference case: compare against Python solver, expected 450 USD.
Set t /h1*h2/;
Parameter price(t) /h1 10, h2 100/;
Scalars capacity /10/, power /5/, eta /1/, initial /0/, degradation /0/;
Positive Variables c(t), d(t), e(t);
Binary Variable mode(t);
Variable profit;
Equations balance(t), chargeLimit(t), dischargeLimit(t), terminal, objective;
balance(t).. e(t) =e= e(t-1) + initial$(ord(t)=1) + eta*c(t) - d(t)/eta;
chargeLimit(t).. c(t) =l= power*mode(t);
dischargeLimit(t).. d(t) =l= power*(1-mode(t));
terminal.. e('h2') =e= initial;
objective.. profit =e= sum(t, price(t)*(d(t)-c(t))-degradation*(c(t)+d(t)));
e.up(t)=capacity;
Model dispatch /all/;
Solve dispatch using mip maximizing profit;
abort$(dispatch.modelstat <> 1) "Expected optimal solution";
abort$(abs(profit.l-450)>1e-6) "Reference objective mismatch";
Display profit.l, c.l, d.l, e.l;
