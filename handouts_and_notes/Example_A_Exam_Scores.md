# Example A: Predicting exam scores

How can a machine learn from data? We will see how in the simple case of predicting students' exam scores from the number of hours they studied. The case is simple, but it will teach you a lot. You will learn much of the terminology and many of the techniques of machine learning, such as loss, gradient descent, overfitting, and the difference between training data and test data. This will give you a good technical foundation, because many of the same concepts apply to the far more complex models used in AI today. A second example will follow. It uses a simple neural network, which is closer to current AI models. But one thing at a time!

## A1. The problem and the data

A teacher wants to predict a student's exam score from how many hours they studied. A sensible approach is to look at past data about the relationship between exams scores and hours of study. Suppose the teacher has access to data from last year's about ten students:  

| Student | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Hours studied | 1 | 2 | 2.5 | 3 | 4 | 4.5 | 5 | 6 | 7 | 8 |
| Exam score | 48 | 52 | 57 | 55 | 66 | 70 | 68 | 79 | 80 | 90 |

A cursory look suggest a pattern: more hours of study correlate with higher scores. But the pattern is not perfect: student 4 studied more than student 3, but scored lower. Real data is always noisy like this. 

These ten students are the **training data**: the examples the machine learns from. The **input** is hours studied; the **target** is the actual score. Based on the training data, what is exactly the relationship between input (hours studied) and target (exam score)?  Once we discover the relationship, can we make an accurate prediction of the target from the input? 

## A2. The model and its weights

Suppose we guess that the relationship between input (hours of study) and target (exam score) should be modeled with a straight line, defined mathematically as follows:

> predicted exam score = **a** × hours of study + **b**

This is our **model class**. This isn't a specific model yet, merely the skeleton of a model. To get a fully specified **model**, both **a** and **b** should be assigned specific values, where:
- **a** is how many extra points each hour of study is worth (the steepness of the line).
- **b** is the baseline score with no study at all (where the line starts).

These two numbers are the model's **weights** (or **parameters**). Textbooks often call **b** the *bias*. Every choice of **a** and **b** gives a different line—that is, a different model—and so different predictions. 

In machine learning, **learning** simply means finding good values for the model's weights (or parameters), in this case **a** and **b**. Different weights will give different lines.  But how do we decide which values are *good*? Nobody tells the machine the answer. The machine has to search for it by learning from the data. To search for good weights (or parameters), we need a measure that tells us how far away the predictions made by a certain model—a line with certain values for the weights **a** and **b**—are relative to the training data. That measure is the **loss**.

## A3. The loss 

Suppose we take a guess and set the two weights **a** and **b** as follows: **a** = 4 and **b** = 50. Our line (the specific model) would then be the following:

> predicted exam score = 4 × hours of study + 50

How good or bad are the predicted scores by this model relative to the training data? For each student, we can compare its predictions with the recorded score in the training data. The difference (predicted score *minus* recorded score) is the **miss**. (Statistics textbooks usually subtract the other way around, recorded *minus* predicted, and call the result the *residual*. The loss is the same either way.)

| Student                    | 1   | 2   | 3   | 4   | 5   | 6   | 7   | 8   | 9   | 10  |
| -------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Predicted (4 × hours + 50) | 54  | 58  | 60  | 62  | 66  | 68  | 70  | 74  | 78  | 82  |
| Real score                 | 48  | 52  | 57  | 55  | 66  | 70  | 68  | 79  | 80  | 90  |
| Miss                       | +6  | +6  | +3  | +7  | 0   | −2  | +2  | −5  | −2  | −8  |
| Miss squared               | 36  | 36  | 9   | 49  | 0   | 4   | 4   | 25  | 4   | 64  |

The **loss** is the average of the squared misses: 

(36 + 36 + 9 + 49 + 0 + 4 + 4 + 25 + 4 + 64) ÷ 10 = 23.1. 

We could have measured the loss in other ways, but this particular way of measuring it is called **mean squared error**. Why do we square the misses? Two reasons: first, so that positive and negative misses don't cancel out (−5 is as bad as +5); and second, so that big misses count much more than small ones (a miss of 8 costs 64; a miss of 2 costs only 4).

Could we do any better? Are there some other values for **a** and **b** that would give a smaller loss? As it turns out, the answer is yes. We know that the best possible model—the optimal line we are looking for—for the training data we have should assign **a** = 5.99, **b** = 40.76, with a loss of **4.6** (a typical miss of about 2 points). We'll see how we can know that in A9 below. 

This is a visual comparison between our original guess and the best model. 

![Two panels. Left: the line score = 4 × hours + 50 with the miss of each student in orange; loss 23.1. Right: the best line score = 5.99 × hours + 40.76 with small misses; loss 4.6](images/exA_01_misses.svg)

In our example, the job of learning from data consists in fitting a line through the training data with the goal of finding the best line, i.e. the line that **minimizes the loss** compared to all possible lines. Learning consists in moving from our initial guess toward the best line, without anyone telling the machine where exactly that best line is. But how does a machine find the best line for us?  To see how, we first need the idea of a loss landscape. 

## A4. The loss landscape

Every pair of weight values (a, b) in our model—recall, the line with equation *predicted exam score = **a** × hours of study + **b***—is associated with a loss relative to some training data.  We can picture that relationship between certain weight values and the loss as a **landscape**: the possible values of **a** run east–west, while the possible values of **b** run north–south, and the height of the ground is the loss. The goal is to find the location that corresponds to the lowest altitude (i.e. where the loss is smallest). 

Pictorially, the loss landscape looks something like this:

![The loss landscape drawn in three dimensions as a curved valley: the start (0, 0) is high on one side, and the lowest loss is on the valley floor](images/exA_02_valley_3d.svg)

The picture below shows the loss landscape from above:

![A map of the loss over a and b, seen from above: rings of equal loss form a long narrow valley, with a star at the lowest point and a dot at the start (0, 0)](images/exA_03_map.svg)

Think of a hiking map which, for each (a, b) location (the weight values), gives the altitude (the loss). Each ring connects points at the same altitude (equal loss), and the star marks the lowest point (**a** = 5.99, **b** = 40.76). Training means getting to the location with the star.

There is a catch: *what if we can't have the whole map?* Calculating the loss at even one location means checking the line against every student. That is still doable in our simple example with only two weights and ten data points. But, in mora realistic examples with billions of weights (or parameters), the landscape has billions of directions, and drawing the full hiking map would be out of the question. We need a way to find low ground without having a full map. But how? It is like hiking looking for the way downhill, but in the fog. This is the challenge of machine learning. 

## A5. Which way is downhill?  The nudge test 

So how do we find our way downhill in the fog? More specifically, how do we find the weight values (a, b) that make the loss the lowest? We'll set our earlier guess aside and start where a machine that knows nothing would start: **a = 0, b = 0**. It could also assign random values. But with zeros for both weights, the model would be:

> predicted exam score = 0 × hours of study + 0

Every prediction would be 0, and every miss would be minus the recorded score in the data. Squaring the misses and averaging them gives a huge loss: 45,903 ÷ 10 = 4,590.3.

To find our way downhill, what do we do? First, we want to determine in which direction (east/west, north/south) the ground slopes downhill, or in other words, which changes to the weights lower the loss. To check that, we can use the **nudge test**: change one weight by a tiny amount, keep the other weight fixed, and see what happens to the loss.

- Nudge **a** from 0 to 0.01. The loss falls from 4,590.30 to 4,584.04, a drop of 6.26.
- Nudge **b** from 0 to 0.01. The loss falls from 4,590.30 to 4,588.97, a drop of 1.33.

We notice two things here. First, both nudges lowered the loss. Second, the two drops are not the same size: nudging **a** helped almost five times as much as nudging **b**. So, from where we stand, both weights should go up, but raising **a** lowers the loss faster than raising **b**.

Keep in mind that the nudge test only describes the ground where we stand, in this case around location (0, 0) where both weights are zero. The nudge test doesn't tell us how far each weight will have to be changed in the end. As we will see, the best line has a = 5.99 and b = 40.76, so **b** will end up rising more than **a**, even though raising **a** helps more at the start around (0, 0).

The other thing to keep in mind is that the size of the nudge should be tiny. If we had raised **a** by 30 instead of 0.01, the loss would have gone *up*, from 4,590 to about 6,540, and we would have wrongly concluded that **a** should go down. A side view of the landscape shows why:

![A side view of the loss as a changes and b stays at 0: a U-shaped valley. A tiny nudge from a = 0 goes downhill; a = 30 is past the valley and higher than the start](images/exA_04_side_view.svg)

You might be asking, why nudge the weights *upwards?* The nudge could go the other way around. Nudging **a** *down* by 0.01 makes the loss *rise* from 4,590.30 to 4,596.57, by 6.27. This is the mirror image of the upward nudge. For a tiny nudge, the ground is basically a straight ramp, so going one way down by some amount means going the other way up by the same amount. 

## A6. The slope and the gradient 

So we know which way we should change the weights, and that, at our current location, changing **a** has more impact on the loss than changing **b**. But how do we actually change the values of the weights **a** and **b**? The nudges themselves can't tell us. We could keep nudging day and night, 0.01 at a time. That would take thousands of nudges. We need to take bigger steps. How big should the steps be? 

Before we get to a formula for how to change the weights so that we lower the loss, we first need to better understand how fast the loss changes around the specific location we are at, in this case (0,0), as we change the weights. The drops themselves we have seen before, 6.26 and 1.33, are absolute numbers and depend on how big a nudge we happened to choose. How fast the loss changes works like speed. How far a car travels depends on how long we watch it. To get its speed, we divide the distance traveled by the time. Similarly, here we should divide the change in the loss by the size of the nudge. For **a** we get −6.26 ÷ 0.01 ≈ −626; for **b**, we get −1.33 ÷ 0.01 ≈ −133. 

Here is a bit of key terminology to keep in mind. How fast the loss changes as a result of changing a weight is called the **slope**. The two slopes together for the two weights are called the **gradient**, which is (−626, −133.0). 

The two slopes in the gradient tell us how fast the loss changes around location (0, 0): the loss falls almost five times as fast when we increase **a** as when we increase **b** (the rate of change is −626 versus −133). The minus sign means that the loss goes *down* as the weight goes *up*.  (A plus sign would mean  the loss goes up as the weight goes up, so we should decrease the weight.) So the two slopes show us two facts: 
	(i) we should increase both weights, and
	(ii) an increase in **a** will result in a greater reduction in the loss than the same increase in **b**. 

But all this seems old news. The drops in the loss resulting from the tiny nudges had already shown us both facts. So what have we gained? The drops depend on the size of the nudge: a nudge twice as big would have given a drop about twice as big. The slopes don't. They describe the ground itself, however tiny the nudge we used to measure it. That is why we can put them into a formula to calculate the new weights, as we'll see in A8. 

> *For the curious: the exact slopes.* Let $x_i$ be the hours studied by student $i$ and $y_i$ that student's real score, for $i = 1, \dots, n$, with $n = 10$. The loss is a function of the two weights. Here the variables are the weights $a$ and $b$. The data, $x_i$ and $y_i$, are fixed numbers.
>
> $$L(a, b) = \frac{1}{n} \sum_{i=1}^{n} (a x_i + b - y_i)^2$$
>
> The **partial derivative** of $L$ with respect to $a$ is the derivative of $L$ when $a$ varies and $b$ is held fixed. It is defined as a limit:
>
> $$\frac{\partial L}{\partial a}(a, b) = \lim_{t \to 0} \frac{L(a + t, b) - L(a, b)}{t}$$
>
> This is the nudge test made exact: $t$ is the size of the nudge, the fraction is the change in the loss divided by the nudge, and the limit is the value the fraction approaches as the nudge shrinks to zero. The partial derivative with respect to $b$ is defined in the same way, with $a$ held fixed. What we called the two slopes are these two partial derivatives.
>
> Differentiating $L$ with the chain rule gives:
>
> $$\frac{\partial L}{\partial a} = \frac{2}{n} \sum_{i=1}^{n} (a x_i + b - y_i)\, x_i \qquad\qquad \frac{\partial L}{\partial b} = \frac{2}{n} \sum_{i=1}^{n} (a x_i + b - y_i)$$
>
> Since $a x_i + b - y_i$ is the miss for student $i$, this says in words: slope for **a** = 2 × average(miss × hours), and slope for **b** = 2 × average(miss).
>
> The gradient is the vector of the two partial derivatives:
>
> $$\nabla L(a, b) = \left( \frac{\partial L}{\partial a}, \frac{\partial L}{\partial b} \right)$$
>
> At $(0, 0)$ every miss is $-y_i$. The average of miss × hours is −313.25 and the average miss is −66.5, so $\nabla L(0, 0) = (2 \times (-313.25),\ 2 \times (-66.5)) = (-626.5,\ -133.0)$, matching the nudge test.
>
> Why not set both partial derivatives to zero and solve for the lowest point directly? In this example we could. The box at the end of A9 shows how, and why this rarely works for other models. 

## A7. Walking downhill, or gradient descent

Let's recap. We are looking for the best model, that is, the line whose predictions give the lowest possible loss on the training data. Finding it means finding the right values for the weights **a** and **b**. The nudge test showed us which way to change each weight to lower the loss, and the slopes told us how fast the loss changes when we do that. What we still need is a method that turns the slopes into new, better weights, and that can be repeated until the loss is as low as we can get it to be.

For a machine to do this, the method must be an **algorithm**: a series of well-specified steps that a machine can follow. The algorithm we will use is called **gradient descent**, because it uses the gradient (the two slopes) to walk downhill. It goes like this:

1. *Start* somewhere: set the weights to zero, or to random values.
2. *Measure* the slope of each weight at the current location, e.g. using the nudge test (or other methods such as backpropagation in more complicated models with more weights).
3. *Update* each weight, using its slope (specifically, using the weight update formula below).
4. *Check* the loss of the model with the new weights.
5. *Repeat* from 2, starting from the new location, until the loss has stopped falling.

Each round of measuring, updating and checking the loss is one **step** of gradient descent.

More complex models with many more weights are trained with gradient descent: measure the slopes, move the weights, check the loss, repeat. What changes is how the slopes are measured (item 2 above). Nudging billions of weights one by one would take far too long. So, instead of the nudge test, the slopes for all the weights are calculated at once, with a procedure called *backpropagation* (see [Example B](Example_B_Spam_Filter.md)). Once backpropagation finds the slopes, gradient descent as described above uses them to change the weights.

Does gradient descent always lead to the lowest possible loss? That depends on the shape of the loss landscape. In our example, gradient descent does lead to the lowest possible loss because the loss landscape is a single valley with one lowest point. (Another proviso is that the step size, or learning rate—explained below—should not be too large.) On the other hand, since the loss landscapes of current AI models can be complicated, with many hills and valleys, there is no guarantee that the lowest point will be found. Still, this is typically not a problem. In practice, an assignment of weights that correspond to a low enough loss usually gives a model that works well. 

## A8. The weight update formula

The key for gradient descent to work is how we get the new weights. This is the job of the **weight update formula**. The new weight is obtained by multiply the slope (at a given point or location) by a small fixed number, called the step size, and then subtracting the result from the old weight:

> new weight = old weight − step size × slope

Why this formula, exactly?  First, look at the minus sign. Each new weight should always go in the direction that lowers the loss. A negative slope means that the loss falls as the weight goes up, so the weight should go up. Subtracting a negative number does that. A positive slope means that the loss rises as the weight goes up, so the weight should go down, and subtracting a positive number does that.  In our example, both slopes for the two weights at (0, 0) are negative, so both weights go up. 

Second, the size of the slope says how big the change in weights should be. Where the ground is steep, the weight should move a lot. Where the ground is gentle, the weight should move a little.  In our example, the slope for **a** is almost five times as large as the slope for **b**, so **a** goes up almost five times as much in this first step. 

Third, consider the **step size**. The slope tells us the *direction* to move and how steep the ground is, but it is not a sensible distance. A slope of −626 means "the loss falls by about 626 for each unit you increase the weight, *right at that location*". If we simply moved **a** by 626, the line would predict a score of over 5,000 for a student who studied 8 hours, and the loss would jump from about 4,600 to more than 8 million. The ground only keeps the same steepness for a very short distance. So we should scale the slope down. With a step size of 0.02, a slope of −626 becomes a change for **a** of about +12.5. (How big should the step size be? That is a human decision, and A10 shows what happens when it is too small or too large.)

Don't confuse the two small numbers. The nudge (0.01) is for *measuring* the slope at a particular location, say (0, 0), and should be tiny. The step size (0.02) is for *moving* the weights and has to be tuned. It is a coincidence that they are both small in our example.

## A9. Gradient descent, step by step

Let's now work out a few steps of gradient descent, while holding a fixed step size of 0.02. 

### Step 1, fully worked

We are starting at a = 0, b = 0, loss 4,590.3, and the nudge test gave slopes of −626.5 for **a** and −133.0 for **b**.

- **a**: 0 − 0.02 × (−626.5) = 0 + 12.53 = 2.53
- **b**: 0 − 0.02 × (−133.0) = 0 + 2.66 = 2.66
- New line: score = 12.53 × hours + 2.66. 
- New loss: 299.06, down from 4,590.30. (We keep two decimals here because the nudges in step 2 will change the loss only slightly.)

This is the new line plotted against the training data we have. 

![The line after step 1 plotted against the ten students, with the misses in orange: far below the students who studied little, above those who studied most](images/exA_05_step1.svg)

The loss is much lower than before, but can we do any better? We note that the line is far too steep: much too low for students who studied little, too high for those who studied a lot. So we can probably do better. 

In more detail, here are the new line's predictions and misses:

| Student | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Hours | 1 | 2 | 2.5 | 3 | 4 | 4.5 | 5 | 6 | 7 | 8 |
| Predicted (12.53 × hours + 2.66) | 15.2 | 27.7 | 34.0 | 40.2 | 52.8 | 59.0 | 65.3 | 77.8 | 90.4 | 102.9 |
| Real score | 48 | 52 | 57 | 55 | 66 | 70 | 68 | 79 | 80 | 90 |
| Miss | −32.8 | −24.3 | −23.0 | −14.8 | −13.2 | −11.0 | −2.7 | −1.2 | +10.4 | +12.9 |

This is where we are now in the loss landscape:

![The map of the loss landscape with an arrow from the start (0, 0) to the position after step 1, most of the way across the map](images/exA_06_map_step1.svg)

### Step 2, fully worked

Now we do exactly the same thing again from the new spot in our loss landscape. We are now in position (12.53, 2.66) with a loss of about 299. Can we go further downhill? We start with a nudge test like before.  We have to measure again, because the old slopes were only true at location (0, 0). At the new location (12.53, 2.66), they will likely be different. The profile of the landscape likely changes at every position. 

**New nudge test:**
- Nudge **a** from 12.53 to 12.54: the loss goes from 299.06 to 298.80, a change of −0.26. Slope for **a** ≈ −0.26 ÷ 0.01 = −26.0.
- Nudge **b** from 2.66 to 2.67: the loss goes from 299.06 to 298.86, a change of −0.20. Slope for **b** ≈ −0.20 ÷ 0.01 = −19.9.

Both slopes are still negative, so both weights should still go up. But notice how much gentler the ground is than at the start (−26 instead of −626 for a). And **b**'s slope is now almost as large as **a**'s: raising the baseline would help the students who studied little, who have the biggest misses.

The step size stays at 0.02. But the slopes are now much smaller, so the weights move much less: **a** moves by 0.52, not 12.53.

**Update:**
- **a**: 12.53 − 0.02 × (−26.0) = 12.53 + 0.52 = 13.05
- **b**: 2.66 − 0.02 × (−19.9) = 2.66 + 0.40 = 3.06
- New loss: 285.8, down from 299.1.

This is a smaller improvement than step 1, because the ground is much flatter here.  The graph below shows the new line, with the previous one in grey. 

![The line after step 2 plotted against the ten students, with the line after step 1 in grey just below it](images/exA_07_step2.svg)

Note that the two lines almost overlap. Since **a** went up by a small bit, the line became a little steeper still. Raising **a** helps the many low-predicted students more than it hurts the two high-predicted ones.  On the map, we have barely moved. We have to zoom in to see it:

![Left: the whole map, with steps 1 and 2 close together at the lower right. Right: a zoomed-in view with an arrow from step 1 to step 2](images/exA_08_map_step2.svg)

### And so on

From here on, every step is the same: measure the slopes, update the weights, check the loss. This is where it leads:

| Step | a (points per hour) | b (baseline) | Loss |
|---|---|---|---|
| 0 | 0 | 0 | 4,590.3 |
| 1 | 12.53 | 2.66 | 299.1 |
| 2 | 13.05 | 3.06 | 285.8 |
| 3 | 13.02 | 3.35 | 281.5 |
| 10 | 12.66 | 5.31 | 253.3 |
| 50 | 10.89 | 14.68 | 139.2 |
| 100 | 9.33 | 22.99 | 67.1 |
| 300 | 6.71 | 36.93 | 7.5 |
| 500 | 6.14 | 39.93 | 4.7 |
| 1,000 | 5.99 | 40.74 | 4.6 |

Note that, given the numbers in the table above, **a** initially goes up and peaks at 13.05 at step 2. From step 3 onwards **a** starts to come down, while **b** keeps rising. The figure below shows the whole journey, on the map and as fitting lines on the data:

![Left: a contour map of the loss over a and b, shaped like a long narrow valley, with the path of gradient descent from (0, 0) to the lowest point. Right: the lines after steps 1, 100 and 1,000 on the student data](images/exA_09_landscape.svg)

Notice that step 1 lower the loss significantly. It jumps almost all the way across the map. After step 1, the next steps move along a flatter, narrow valley in the loss landscape. The right panel shows the same journey as a process of fitting lines to the data. The new model with new weights after step 1 is a line that is still far too steep, but reasonably close to the data overall. Later on, the line becomes less steep (that is, **a** gets lower) but shifts upwards quite a bit (that is, weight **b** rises).

So, as noted before, gradient descent is like walking downhill in fog: feel the slope under your feet, take a step, and feel again. It never needs to see the whole landscape.


> *For the curious: why not just solve for the lowest point?* Calculus gives a formula for the slope at any point, and at the lowest point both slopes are zero. So why not set both slope formulas to zero and solve? Recall the two partial derivatives from A6. At the lowest point both are zero:
>
> $$\frac{2}{n}\sum_{i=1}^{n}(a x_i + b - y_i) = 0 \qquad\qquad \frac{2}{n}\sum_{i=1}^{n}(a x_i + b - y_i)\,x_i = 0$$
>
> Divide both by 2. What remains are averages over the ten students, and we can split them into parts:
>
> $$a \cdot \text{avg}(x) + b - \text{avg}(y) = 0 \qquad\qquad a \cdot \text{avg}(x^2) + b \cdot \text{avg}(x) - \text{avg}(xy) = 0$$
>
> These averages are just numbers we can compute from the data: avg(x) = 4.3, avg(y) = 66.5, avg(x²) = 23.05 and avg(xy) = 313.25. So we have two equations with two unknowns, a and b:
>
> $$4.3\,a + b = 66.5 \qquad\qquad 23.05\,a + 4.3\,b = 313.25$$
>
> The first gives $b = 66.5 - 4.3a$. Put that into the second:
>
> $$23.05\,a + 4.3\,(66.5 - 4.3\,a) = 313.25 \;\Rightarrow\; 4.56\,a = 27.3 \;\Rightarrow\; a \approx 5.99, \quad b \approx 40.76$$
>
> This is the same assignment of weights we got from gradient descent, with no steps at all. It is guaranteed to be the lowest point because this landscape is a single valley with one bottom. The method is called **least squares**, and goes back to the mathematicians Legendre and Gauss, around 1800.
>
> The catch is that this method works only for simple models. It works here because the two equations are simple enough to solve. In [Example B](Example_B_Spam_Filter.md), a single neuron with three weights is already enough to break this method. We can write the equations down, but no formula solves them. Even more, a neural network used in current AI models gives rise to billions of such equations with billions of weights, all tangled together. Gradient descent doesn't need to solve them. It only needs the slopes at the current location, one step at a time. Since gradient descent is the more general method, we have applied it to our simple example as well.


## A10. How big should each step be?

Via gradient descent, we found the best possible line whose predictions minimize the loss based on the training data we have. But we made two choices about training without explaining them. It is worth looking back. 

First, recall that we used a step size of 0.02 in gradient descent. Why? What about smaller or larger ones?  The step size, also called the **learning rate**, matters a great deal.  Here is what would happen (vertical axis is the loss, while the horizontal axis is the number of steps):

![Two charts of the loss for four step sizes, on a scale where each gridline is ten times the one below. Left, the first 30 steps: 0.045 climbs past a million while the others fall. Right, all 600 steps: 0.01 falls slowly, 0.02 steadily, 0.04 reaches the bottom first](images/exA_10_step_sizes.svg)


- 0.01: it is a safe step size but leads to very slow training. After 600 steps, gradient descent has still not reached the bottom of the loss. 
- 0.02: it is the step size we used in the example. The bottom is reached in about 500 steps.
- 0.04: it is slow at first, but then it is the fastest.  The bottom is reached in about 250 steps. 
- 0.045: this step size is bad. The loss passes a million by about step 20. Training blows up.

In this example, training blows up with any step size above about 0.042. The best step size is often not far below that point, but for large models there is no easy way to know in advance where the point is. In practice, people find a good step size by trying several values. 

**Try it:** the Gradient Descent Playground lets you change the step size and watch each step.

## A11. All students at once, or one at a time?

A second decision we made was that, for each step in gradient descent, we used all ten students to compute the loss and then the slopes. That is called **full-batch** gradient descent. With millions of examples in a realistic dataset, every step would be very slow. Real training often uses **mini-batches**, a small part of the data per step, from a few dozen to many thousands of examples. It is also possible to use just one example at a time: each step is then very cheap, but it listens to only one student, so the path downhill wobbles. 

Here are two words not to confuse: **step** and **epoch**. A step is one update of the weights during gradient descent. An epoch is one full pass through all the training data. How many steps make one epoch depends on how many data points we use at a time:

| Students per step | Steps in one epoch |
|---|---|
| All 10 (full batch) | 1 |
| 5 (mini-batch) | 2 |
| 1 at a time | 10 |

To finish gradient descent, we usually go through the training data many times. In A9, each step used all ten students, so each step was one epoch, and our 1,000 steps were 1,000 epochs.

## A12. Does the model work on new students?

Training is done. Via gradient descent, the machine found good values for **a** and **b**, at least relative to the training data. But does the resulting model work for students never seen before? 

The point of finding the best model is to correctly predict scores for students the model has *not* seen before. How can we check that it does? The obvious way is to keep some data points aside and not use them in training, and test the model against those data. These are called the **test data**.  It would be circular to test our model on the training data themselves. It would be like giving a class an exam whose questions and answers the students have already seen.

So suppose the teacher has the records of five other students. They are not among the ten  students in the training data, so they were not used in training:

| New student | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|
| Hours studied | 1.5 | 3.5 | 5.5 | 6.5 | 7.5 |
| Real score | 51 | 59 | 74 | 77 | 86 |

Our best model (our best line) is:  

> predicted score = 5.99 × hours + 40.76. 

We now can use it to predict the scores of the new students, and then we compare the predictions with the recorded scores, just as we did earlier with the training data:

| New student | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|
| Line predicts | 49.7 | 61.7 | 73.7 | 79.7 | 85.7 |
| Real score | 51 | 59 | 74 | 77 | 86 |
| Miss | −1.3 | +2.7 | −0.3 | +2.7 | −0.3 |
| Miss squared | 1.69 | 7.29 | 0.09 | 7.29 | 0.09 |

The average of the squared misses is (1.69 + 7.29 + 0.09 + 7.29 + 0.09) ÷ 5 ≈ 3.3. So we now have two losses for the same line:

- The **training loss** is the loss on the ten students used in training: 4.6.
- The **test loss** is the loss on the five new students: 3.3.

The two are close, which is good news. Our line works as well on students it has not seen as on those it was trained on. The test loss is lower, but with only five new students this is probably luck.

## A13. Can we do better? The risk of overfitting 

Our line is reasonably good, but not perfect. Its training loss is 4.6, not 0. Could we do better? And if a model fits the training data better, would it also do better on new data?

We know that no straight line can do better than ours on the training data, so we need a different kind of model, for example, a curve that can bend. The simplest way to get one is to add one extra weight, **c**, multiplied by the square of the hours:

> predicted exam score = a × hours + b + c × hours²

This is a new model class, with 3 weights instead of 2. After training on the same ten students, the best weights are a = 5.41, b = 41.76 and c = 0.06. Since **c** is so small, the curve is almost straight. The training loss goes down only a little, from 4.6 to 4.5. The test loss goes down a little too, from 3.3 to 2.9. So far, so good.

How was this curve trained? We can do it just as we did for the line. At each step, we nudge each of the three weights to measure its slope, and then update it with the same formula (with a much smaller step size). Nobody could do this by hand: it takes about 100,000 steps, but a computer does it quickly. (To get the weights, the easiest way is to use a Python tool that fits curves to data, such as [polyfit](https://numpy.org/doc/stable/reference/generated/numpy.polyfit.html).)

Why stop there? We can keep adding weights in the same way, one for hours³, one for hours⁴, and so on. Each new weight lets the curve bend more. With 10 weights, from **a** to **j**, the model is:

> predicted exam score = a × hours + b + c × hours² + d × hours³ + … + j × hours⁹

With 10 weights, the curve can bend enough to pass *exactly* through all ten data points in the training data. Every miss is zero, so the training loss is **0**. That looks perfect! 

But let's test these curves on the five new students, as we did with the line:

| Number of weights | Training loss | Test loss |
|---|---|---|
| 2 (our line) | 4.6 | 3.3 |
| 3 | 4.5 | 2.9 |
| 8 | 2.9 | 21.0 |
| 10 | 0 | **859** |

The training loss goes down as we add more weights, but the test loss does not. A model with 8 weights has a test loss much worse than the line's. A model with 10 weights is even worse. 

What went wrong? The figure shows our line on the left and the curve with 10 weights on the right. The circles are the students in the training data, and the diamonds are the new ones.

![Left: the line fits both the training students and five new students (hollow diamonds) well. Right: a very flexible curve passes exactly through every training student but swings wildly, missing the new students badly](images/exA_11_overfit.svg)

The curve goes through every circle, but between circles it swings wildly. So it ends up missing most of the diamonds by a lot. 

So a lower training loss does not guarantee a lower test loss. Real data are noisy. The line ignores small ups and downs and follows the general pattern. The curve bends to follow every student. It is as though it memorizes the noise in the training data without learning the actual pattern. This is called **overfitting**. (The opposite problem, a model too simple to capture the pattern, is called **underfitting**.)  

> *For the curious: try it yourself.* This short Python program trains the models in this section and computes their losses. You don't need to install anything: paste it into a free online notebook such as [Google Colab](https://colab.research.google.com) (you need a Google account) and run it. Then change the number of weights and run it again. You can also change the data, or add students of your own: each new student needs one number in the hours list and one in the scores list. Lines that start with `#` are notes for the reader; the computer ignores them.
>
> ```python
> # numpy is a standard Python package for working with numbers
> 
> import numpy as np
>
> # THE DATA
> # Ten students as training data: hours studied and recorded scores
> 
> training_hours  = [1, 2, 2.5, 3, 4, 4.5, 5, 6, 7, 8]
> training_scores = [48, 52, 57, 55, 66, 70, 68, 79, 80, 90]
>
> # The five new students, NOT used in training
> 
> new_hours  = [1.5, 3.5, 5.5, 6.5, 7.5]
> new_scores = [51, 59, 74, 77, 86]
>
> # THE MODEL CLASS
> # 2 weights is a straight line, 3 or more weights is a curve
> # Change the number below and run the program again: try 2, 3, 8.
> 
> number_of_weights = 10
>
> # TRAINING
> # polyfit finds the weights with the lowest training loss
> # It takes three arguments: hours, scores, and the highest power 
> # For a line y = ax + b with two weights a and b, its highest power is 1
> 
> highest_power = number_of_weights - 1
> weights = np.polyfit(training_hours, training_scores, highest_power)
>
> # COMPUTE THE LOSS
> 
> def compute_loss(hours, real_scores):
>     predicted_scores = np.polyval(weights, hours)   # the model's predictions
>     misses = predicted_scores - real_scores         # predicted minus real
>     return np.mean(misses ** 2)                     # square the misses, then average
>
> # RESULTS
> # Use the same procedure twice: on the training data and on the new data
> 
> training_loss = compute_loss(training_hours, training_scores)
> test_loss = compute_loss(new_hours, new_scores)
>
> print("Number of weights:", number_of_weights)
> print("Training loss:", round(training_loss, 1))
> print("Test loss:", round(test_loss, 1))
> ```
>
> The line with `np.polyfit` does all the training. This is the `polyfit` tool linked above. It doesn't walk downhill step by step. It solves for the best weights directly, as in the box at the end of A9. 

## A14. What the machine learns and what people decide

Gradient descent finds the weights that minimize the loss on the training data, *for the model class we gave it*. But gradient descent didn't choose a line over a curve, or 2 weights over 10. It didn't check the model on new students either. Those decisions were ours. And they matter a great deal. If we had looked only at the training loss, we would have picked the curve with 10 weights, which did worst of all on the new students.

Two kinds of choices went into our model. Only the first was learned from the data.

1. *What value to give the weights of the model.* In our example, the weights were **a** and **b**. The learning algorithm, gradient descent in our case, found the best values for those.

2. *How to pick the hyperparameters of the model*. These are settings that people choose *before* training starts. There are two kinds of hyperparameters:

	- Some hyperparameters decide the model class we use in training. It could be a straight line, a curve, or something else. It could have 2 weights, 10 or many billions. (For a neural network, we should decide how many layers, how many neurons in each layer, and so on.) 
	- Other hyperparameters matter for how training is done, such as the step size (A10 above), how many students to use at each step (A11 above), and the number of steps.

People choose the hyperparameters by trying several options and comparing how well they do on data not used in training. That is what we did in A13. The search for good hyperparameters can be automated, but people still decide which options to try and how to compare them.

Now, what data should we use to compare models with different hyperparameters? Not the training data: the curve with 10 weights would always win. What about the test data? Then we would be using the same data twice, first to choose the best model, and then to check how good it is.  So it is customary to split the data into three parts, not just two:

- The **training data** are used to find the best weights (say, by gradient descent).
- The **validation data** are used to compare options about the hyperparameters, such as the number of weights or the step size, and to choose among them.
- The **test data** are kept separate until the end, for an honest final check of the chosen model.

There is a third kind of choice that lies even further outside training.

3. *How to formulate the problem for which we need a model*. We should think about what we want to predict and how. We chose to predict exam scores. But why are we interested in exam scores? Is it because they are a good measure of student learning? What if they are not? Next, we should think about which data to collect and then use. We used data about hours of study, but not data about hours of sleep or help at home. We also used last year's class. Will this year's be similar? There are many questions that go into formulating the problem. 

 It's easy to say that a model "learned from the data", as if nobody had decided anything. But the machine only searches for the best weights *within* the countless choices that people have made, either implicitly or explicitly. 

## Glossary

| Term | Plain meaning | Where |
|---|---|---|
| **Batch / mini-batch** | The examples used to compute one step | A11 |
| **Epoch** | One full pass through the training data | A11 |
| **Generalisation** | Doing well on new data, not only on the training data | A12 |
| **Gradient** | The list of slopes, one per weight | A6 |
| **Gradient descent** | Repeatedly stepping every weight against its slope | A7, A9 |
| **Hyperparameter** | A setting chosen by people before training (step size, number of steps, model size) | A10, A11, A14 |
| **Label / target** | The correct answer for a training example | A1 |
| **Learning rate (step size)** | How far each step moves | A8, A10 |
| **Loss** | One number measuring how wrong the model is | A3 |
| **Loss landscape** | The loss for every possible setting of the weights, pictured as terrain | A4 |
| **Mean squared error** | The average of the squared misses | A3 |
| **Overfitting / underfitting** | Memorising the training data's noise / being too simple to capture the pattern | A13 |
| **Parameter / weight** | An adjustable number in the model, found by training | A2 |
| **Slope** | How much the loss changes per small change in one weight (the nudge test) | A6 |
| **Step** | One update of the weights | A7, A11 |
| **Training / validation / test data** | Data to learn from / to tune settings / to check honestly at the end | A12, A14 |

---

*Written by Marcello Di Bello with the help of Claude, which also created the figures and the Python code.*
