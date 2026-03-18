
# Module definition: Routing Solver

Routing planning and optimization, for example, applied to the following problem types:

* Pick up & Delivery routes with time windows ([PDPTW](https://www.hexaly.com/docs/last/exampletour/pdptw.html))
* Surveillance routes 
* VRP for AGVs routing (Automated Guided Vehicle)


# General Mathematical Model
For solving the four/five motivating routing problems types mentioned in the previous section, we define a general ¿MCVRP? model (family of models), for which any of the particular problem types is a particular case, with only some restriccions used and other 'minor' changes.

We denote the multi-trip version of the CVRP (Capacitated Vehicle
Routing Problem) as MCVRP.

![Alt text](OptimToyExample.png)*Toy example of a MCVRP problem*

In this section, we formulate our MCVRP as an integer linear programming model (ILP). For that, we first define the sets, parameters and decision variables that intervene in the problem, and then derive the integer programming model.


## Sets
- $W=\{w_1,w_2,\dots\}$: Set of warehouses.
- $S=\{s_1,s_2,\dots\}$: Set of stores.
- $I=\{i_1,i_2,\dots\}$: Set of items.
- $V=\{v_1,v_2,\dots\}$: Set of delivery vehicles.
- $R=\{0,1,2,\dots,|S|-1\}$: Set of routes.
- $A_v \subseteq I$: Set of items that vehicle $v \in V$ can transport. Usually we will only have a couple of different types of vehicles.

## Parameters
-  $\textit{\small demand}_{s,i}$: Demand in store $s\in S$ of item $i \in I$.
-  $\textit{\small capWeight}_v$: Capacity, in weight, of vehicle $v \in V$ (not necessarily the same for all vehicles).
-  $\textit{\small capVolume}_v$: Capacity, in volume, of vehicle $v \in V$ (not necessarily the same for all vehicles).
-  $\textit{\small weight}_i$: Weight of item $i \in I$.
-  $\textit{\small volume}_i$: Volume of item $i \in I$.
-  $\textit{\small fixedCost}_v$: Daily fixed cost of employing vehicle $v \in V$. % per route
-  $\textit{\small stock}_{w,i}$: Supply/stock of item $i \in I$ in warehouse $w \in W$.
-  $\textit{\small time}_{j,k}$: Time needed to move between locations $j,k \in W \cup S$.
-  $\textit{\small timeCost}_{v}$: Transportation cost of vehicle $v \in V$ per time unit.
-  $\textit{\small workday}_v$: Daily working time units for vehicle $v \in V$.

## Decision Variables
- $ x_{j,k}^{v,r} = \begin{cases} 1 & \text{if vehicle \textit{v} goes directly from location \textit{j} to location \textit{k} with route \textit{r}} \\ 0 & \text{otherwise} \end{cases} $
- $y_{i,w,s}^{v,r} \in \mathbb{Z}^{\geq 0}$: Units of item $i$ that warehouse $w$ delivers to store $s$ through vehicle $v$ and route $r$.
- $ z_{w,s}^{v,r}=\begin{cases} 1 & \text{if warehouse \textit{w} serves store \textit{s} through vehicle \textit{v} and route \textit{r}} \\ 0 & \text{otherwise} \end{cases} $


## Objective Function - Minimize total cost
We are concerned with the determining the routes minimizing the cost of supplying the stores. This is achieved by minimizing the objective function

$$
\sum_{j \in W}\sum_{k \in S}\sum_{v \in V} \textit{\footnotesize fixedCost}_v \, x_{j,k}^{v,0} + \sum_{j,k \in W \cup S}\sum_{v \in V}\sum_{r \in R}  \textit{\footnotesize timeCost}_{v} \, \textit{\footnotesize time}_{j,k} \, x_{j,k}^{v,r},
$$

where the first term denotes the fixed costs associated to the vehicles used and, the second, the costs associated to the routes of each vehicle.

## Constraints
Additionally, several constraints must be satisfied. 

### Satisfy Demand
We want to, exactly, meet the demand of all stores $s$ for all items $i$ (alternatively meet or surpass demand with '$\geq$')

$$
    \sum_{w \in W} \sum_{v \in V} \sum_{r \in R} y_{i,w,s}^{v,r} = \textit{\footnotesize demand}_{s,i}, \quad \forall \, s \in S, \, i \in I.
$$

### Not exceed stock of warehouse w for any product i
We also need to ensure that the stock of any product available in the warehouses are not surpassed

$$
    \sum_{s \in S} \sum_{v \in V} \sum_{r \in R} y_{i,w,s}^{v,r} \leq \textit{\footnotesize stock}_{w,i}, \quad \forall \, w \in W, \, i \in I.
$$

### Routes only visit at most once each store
A route cannot visit a store more than once
$$
    \sum_{j \in W \cup S} x_{j,k}^{v,r} \leq 1, \quad \forall \, k \in S, \, v \in V, \, r \in R.
$$

### Vehicles cannot exceed their weight capacity
The weight of the items transported by each vehicle during its route cannot exceed its maximum carrying capacity, in weight or volume,
$$
    \sum_{i \in I} \sum_{w \in W} \sum_{s \in S} \textit{\footnotesize weight}_i \, y_{i,w,s}^{v,r} \leq \textit{\footnotesize capWeight}_v, \quad \forall \, v \in V, \, r \in R,\\
$$

### Vehicles cannot exceed their volume capacity
Same for the volume
$$
    \sum_{i \in I} \sum_{w \in W} \sum_{s \in S} \textit{\footnotesize volume}_i \, y_{i,w,s}^{v,r} \leq \textit{\footnotesize capVolume}_v, \quad \forall \, v \in V, \, r \in R.
$$

### Special Vehicles
Furthermore, some products might for example need the use of refrigerator trucks to preserve the cold chain. In this case, when there are different sets $A_v$, we add constraints
$$
    \quad \sum_{i \in I \setminus A_v} \sum_{w \in W} \sum_{s \in S} \sum_{r \in R} y_{i,w,s}^{v,r} = 0, \qquad \forall \, v \in V,
$$
to make sure we only pack items in the vehicles that are capable of transporting them

### Route continuity
It is also important to maintain the continuity of the routes. For example, in the previous Figure of the toy example, given that vehicle $v_3$ goes from $S_6$ to $S_3$ in the route/trip number 0 ($x_{S_6,S_3}^{v_3,0}=1$) there must be another edge in that same route/trip that connects some previous node $j$ to $S_6$ via vehicle $v_3$ ($x_{j,S_6}^{v_3,0}=1$). 

Constraints
$$
    x_{k,n}^{v,r} - \sum_{j \in W \cup S} x_{j,k}^{v,r} \leq 0, \quad \forall \,\, k \in S,\,\, n \in W \cup S, \,\, v \in V, \,\, r \in R,
$$
ensure that each vehicle that goes from a store to another, comes from a previous store in the route or a warehouse.

### Vehicles/route can not start from same node twice (splitting)
We also need to ensure that vehicles cannot move at the same time from the same vertex to different ones (splitting)
$$
    \sum_{k \in W \cup S} x_{j,k}^{v,r} \leq 1, \qquad \forall \, j \in W \cup S, \, v \in V, \, r \in R,
$$

### No turn backs
And avoid *turn backs*
$$
    x_{j,k}^{v,r} + x_{k,j}^{v,r} \leq 1, \qquad \forall \, j,k \in W \cup S, \, v \in V, \, r \in R.
$$

### Vehicle v cannot start 2 routes from 2 w (SOBRA?!?!?!?)
Furthermore we require that routes can only start at one warehouse 
$$
    \sum_{j \in W} \sum_{k \in S} x_{j,k}^{v,r} \leq 1, \qquad \forall \, v \in V, \, r \in R,
$$

### A route can only go to a warehouse once
Also we need to ensure that they can only go to at most one warehouse (route end) 
$$
    \sum_{j \in W \cup S} \sum_{k \in W} x_{j,k}^{v,r} \leq 1, \qquad \forall \, v \in V, \, r \in R.
$$

### Not exceed workday time units
We ensure that vehicles do not exceed their daily working time through
$$
    \sum_{j,k \in W \cup S} \sum_{r \in R} x_{j,k}^{v,r} \textit{\footnotesize time}_{j,k} \leq \textit{\footnotesize workday}_v, \qquad \forall \, v \in V,
$$

### Existance of preceding route that ends in starting warehouse (for all minus route 0)
And that there is a preceding route for all $r$ minus $r=0$ (starting route) that ends in the starting warehouse through 
$$
    \sum_{k \in S} x_{w,k}^{v,r} - \sum_{j \in S } x_{j,w}^{v,r-1} = 0, \qquad \forall \, v \in V, \, r \in R \setminus \{0\}, \, w \in W.
$$

### Relation x and y via z  (1) // Si w envia algo de i a s via v -> z[w,s,v]=1
Finally we relate variables $y$ (which do not appear in the objective function) and $x$, through variable $z$ and three types of constrains. The first one makes sure that to satisfy store demands, positive $y$'s, the corresponding $z$'s must be $1$,  
$$
    y_{i,w,s}^{v,r} \leq \textit{\footnotesize stock}_{w,i} z_{w,s}^{v,r}, \qquad \forall \, i \in I, \, w \in W, \, s \in S, \, v \in V, \, r \in R,
$$

### Relation x and y via z  (2) // Si w envia/conectado con s via v-r -> existe arista de v-r que llega a s
The second and third ensure that the necessary edges $x$'s exist, whith the associated costs in the objective function,
$$
    \sum_{j \in \{w\} \cup S} x_{j,s}^{v,r} \geq z_{w,s}^{v,r}, \qquad \forall \, w \in W, \, s \in S, \, v \in V, \, r \in R,
$$

### Relation x and y via z  (3) // Si w envia conectado con s via v-r -> existe arista de v-r que una a w con alguna tienda k
$$
    \sum_{k \in S } x_{w,k}^{v,r} \geq z_{w,s}^{v,r}, \qquad \forall \, w \in W, \, s \in S, \, v \in V, \, r \in R,
$$
they guarantee that if $w$ serves $s$ through $v$ and $r$ then there is an edge that arrives to $s$ and one that goes from $w$ to some store $k$ (route is *initiated*), respectively.


## Return to a garage
Until know until now we had assumed that delivery vehicles belong to an external company and we are only charged for the movements between Warehouses and Stores. If that was not the case, or the vehicles were from the company itself, we would have a set of garages $G$, to which all vehicles must return at the end of their workday (providing there is space left). This can be modeled by adding a set $G=\{g_1,g_2,\dots\}$ with the garages, parameters $\{\textit{\footnotesize garageCap}_g\}_{g \in G}$ with the number of parking spaces at each garage, adding the garages to the time matrix ($\textit{\footnotesize time}_{j,k}$ with $j,k \in W \cup S \cup G$), changing $x_{j,k}^{v,0}$ for $x_{j,k}^{v,1}$ in the objective function, $R=\{0,\dots,|S|\}$, and several changes in the constrains of the model. 

The route continuity constrains must be replaced by
$$
    \sum_{j \in W \cup S } x_{j,s}^{v,r} - \sum_{k \in W \cup S \cup G } x_{s,k}^{v,r} = 0 \qquad \forall \, s \in S, \, v \in V, \, r \in R.
$$

which ensure that if route $r$ of vehicle $v$ moves from a warehouse/store $j$ to a store $s$, then it continues to another node $k$. In constrains '*Existance of preceding route that ends in starting warehouse (for all minus route 0)*' $j \in S$ is replaced by $j \in S \cup G$.

We must also add the following six new types of constrains.

### Route r=0 goes from a garage to a warehouse only
$$
    \sum_{j \in W \cup S } \sum_{k \in S \cup G } x_{j,k}^{v,0} = 0 \qquad \forall \, v \in V,
$$

### Vehicle v can at most once leave from one garage g in G to another node (start of vehicle workday)
<!---
Vehicle v cannot leave G more than one time (start of vehicle workday)
$$
    \sum_{k \in W \cup S \cup G} \sum_{r \in R } x_{j,k}^{v,r} \leq 1 \qquad \forall \, j \in G, \, v \in V.
$$
 -->
$$
    \sum_{k \in W \cup S \cup G} \sum_{r \in R } \sum_{j \in G } x_{j,k}^{v,r} \leq 1 \qquad \forall \, v \in V.
$$

###  Vehicles can only leave from a garage to another node in route/trip number 0 (Redundante ??)
$$
    \sum_{r \in R \setminus \{0\} } \sum_{k \in W \cup S \cup G} \sum_{j \in G } x_{j,k}^{v,r} = 0 \qquad \forall \, v \in V.
$$

###  All vehicle that is used, starts a r=0 from a g to a w
<!--- 
All vehicle that is used, r=1 from a w to s, starts a r=0 from a g to a w ¿?
$$
    \sum_{j \in W} \sum_{k \in S} x_{j,k}^{v,1} - \sum_{j \in G} \sum_{k \in W} x_{j,k}^{v,0} = 0 \qquad \forall \, v \in V,
$$
 -->
$$
    \sum_{j \in W} \sum_{k \in S} x_{j,k}^{v,r} - \sum_{j \in G} \sum_{k \in W} x_{j,k}^{v,0} \leq 0 \qquad \forall \, v \in V, \, r \in R. % \setminus \{0\}.
$$


### All vehicle that starts in a G, i.e. is used, returns to a garage
$$
    \sum_{j \in G} \sum_{k \in W} x_{j,k}^{v,0} - \sum_{j \in S} \sum_{k \in G} \sum_{r \in R} x_{j,k}^{v,r} = 0 \qquad \forall \, v \in V.
$$

### Not exceed garage capacity
$$
    \sum_{j \in S} \sum_{v \in V} \sum_{r \in R} x_{j,g}^{v,r} \leq \textit{\footnotesize garageCap}_g \qquad \forall \, g \in G.
$$
