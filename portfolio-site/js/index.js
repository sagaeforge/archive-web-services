var Box1HoverActions = document.getElementById("box1");
Box1HoverActions.addEventListener("mouseover", function name1() {
  var LeftArrows = document.getElementById("box1_LeftArrows");
  LeftArrows.style.left = 250 + "px";
});
Box1HoverActions.addEventListener("mouseout", function name2() {
  var LeftArrows = document.getElementById("box1_LeftArrows");
  LeftArrows.style.left = 200 + "px";
});

var Box2HoverActions = document.getElementById("box2");
Box2HoverActions.addEventListener("mouseover", function name() {
  var LeftArrows = document.getElementById("box2_LeftArrows");
  LeftArrows.style.left = 345 + "px";
});
Box2HoverActions.addEventListener("mouseout", function name2() {
  var LeftArrows = document.getElementById("box2_LeftArrows");
  LeftArrows.style.left = 295 + "px";
});
