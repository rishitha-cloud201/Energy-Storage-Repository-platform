/* Illustrative SAS revenue summary; replace sample rows with exported runs. */
data scenarios;
 input scenario revenue_usd;
 datalines;
1 120
2 150
3 90
4 180
5 110
;
run;
proc means data=scenarios mean std min max p5 p95;
 var revenue_usd;
run;
