#ifndef _PARETO_RANK3D_H_
#define _PARETO_RANK3D_H_
/****************************************************************************

   3D nondominated sorting based on the single-sweep staircase algorithm by:

   Buchsbaum, A., Goodrich, M. Three-Dimensional Layers of Maxima.
   Algorithmica 39, 275–286 (2004). https://doi.org/10.1007/s00453-004-1082-5


   This simple algorithm requires O(n * log(n) * log(k + 1)), where n is the
   number of points and k the number of fronts, so O(n \log^2 n) in the worst
   case, with O(n) auxiliary memory, including an O(log n) AVL recursion stack.

   This is not the faster O(n \log n) algorithm described in the same paper
   that uses fractional cascading.

******************************************************************************/

#include <limits.h>
#include "nondominated.h"

typedef struct avl2d_node_t {
    struct avl2d_node_t * left;
    struct avl2d_node_t * right;
    double x;
    double y;
    int height;
} avl2d_node_t;

static inline int
avl2d_height(const avl2d_node_t *node)
{
    return node != NULL ? node->height : 0;
}

static inline void
avl2d_fix_height(avl2d_node_t *node)
{
    const int left = avl2d_height(node->left);
    const int right = avl2d_height(node->right);
    node->height = 1 + MAX(left, right);
}

static avl2d_node_t *
avl2d_rotate_left(avl2d_node_t *node)
{
    avl2d_node_t *root = node->right;
    node->right = root->left;
    root->left = node;
    avl2d_fix_height(node);
    avl2d_fix_height(root);
    return root;
}

static avl2d_node_t *
avl2d_rotate_right(avl2d_node_t *node)
{
    avl2d_node_t *root = node->left;
    node->left = root->right;
    root->right = node;
    avl2d_fix_height(node);
    avl2d_fix_height(root);
    return root;
}

/**
   Rebalance a node whose two children are valid AVL trees.
   Their heights may differ by more than two after a bulk deletion.
*/
static avl2d_node_t *
avl2d_balance(avl2d_node_t *node)
{
    int balance = avl2d_height(node->left) - avl2d_height(node->right);

    if (balance > 2) {
        avl2d_node_t *left = node->left;
        node->left = left->right;
        left->right = avl2d_balance(node);
        node = left;
        balance = avl2d_height(node->left) - avl2d_height(node->right);
    } else if (balance < -2) {
        avl2d_node_t *right = node->right;
        node->right = right->left;
        right->left = avl2d_balance(node);
        node = right;
        balance = avl2d_height(node->left) - avl2d_height(node->right);
    }

    /* Both children are AVL, and their heights now differ by at most two. */
    avl2d_fix_height(node);
    if (balance > 1) {
        if (avl2d_height(node->left->left) < avl2d_height(node->left->right))
            node->left = avl2d_rotate_left(node->left);
        return avl2d_rotate_right(node);
    }
    if (balance < -1) {
        if (avl2d_height(node->right->right) < avl2d_height(node->right->left))
            node->right = avl2d_rotate_right(node->right);
        return avl2d_rotate_left(node);
    }
    return node;
}

/** Keep only the prefix whose x coordinates are strictly less than x. */
static avl2d_node_t *
avl2d_trim_x_lt(avl2d_node_t *root, double x)
{
    while (root != NULL && root->x >= x)
        root = root->left;
    if (root == NULL)
        return NULL;

    root->right = avl2d_trim_x_lt(root->right, x);
    return avl2d_balance(root);
}

/** Keep only the suffix whose y coordinates are strictly less than y. */
static avl2d_node_t *
avl2d_trim_y_lt(avl2d_node_t *root, double y)
{
    while (root != NULL && root->y >= y)
        root = root->right;
    if (root == NULL)
        return NULL;

    root->left = avl2d_trim_y_lt(root->left, y);
    return avl2d_balance(root);
}

/**
   Remove the contiguous redundant range and insert one fresh pool node.
   No existing entry may weakly dominate (node->x, node->y).
   Detached nodes stay in the pool until final cleanup.
*/
static avl2d_node_t *
avl2d_update(avl2d_node_t *root, avl2d_node_t *node)
{
    if (root == NULL)
        return node;

    if (root->x < node->x) {
        root->right = avl2d_update(root->right, node);
    } else if (root->y < node->y) {
        root->left = avl2d_update(root->left, node);
    } else {
        node->left = avl2d_trim_x_lt(root->left, node->x);
        node->right = avl2d_trim_y_lt(root->right, node->y);
        root = node;
    }
    return avl2d_balance(root);
}

/**
   Within a frontier, x strictly increases and y strictly decreases.
   Therefore the greatest x <= query.x has the smallest eligible y.
*/
static bool
avl2d_front_dominates(const avl2d_node_t *root, double x, double y)
{
    const avl2d_node_t *predecessor = NULL;
    while (root != NULL) {
        if (root->x <= x) {
            predecessor = root;
            root = root->right;
        } else {
            root = root->left;
        }
    }
    return predecessor != NULL && predecessor->y <= y;
}

void
pareto_rank_3d(int * restrict rank, const double * restrict points, size_t size)
{
    ASSUME(size >= 2);
    memset(rank, 0, sizeof(*rank) * size);

    const double **p = generate_row_pointers_asc_rev_3d(points, size);
    avl2d_node_t *pool = MOOCORE_MALLOC_SIZE(size, sizeof(*pool) + sizeof(avl2d_node_t *));
    avl2d_node_t **front = (void *)(pool + size);

    // The first sorted point is nondominated and seeds front zero.
    const double * restrict p0 = p[0];
    pool[0].left = NULL;
    pool[0].right = NULL;
    pool[0].x = p0[0];
    pool[0].y = p0[1];
    pool[0].height = 1;
    front[0] = &pool[0];
    // Skip copies of the first point.
    size_t k = 1;
    while (k < size && all_equal_double(p0, p[k], 3))
        k++;

    size_t nfront = 1, used = 1;
    while (k < size) {
        const double * restrict pk = p[k];
        const double x = pk[0], y = pk[1];
        // Find the first front that does NOT dominate (x,y).
        size_t lo = 0, hi = nfront;
        do {
            const size_t mid = lo + (hi - lo) / 2;
            if (avl2d_front_dominates(front[mid], x, y))
                lo = mid + 1;
            else
                hi = mid;
        } while (lo < hi);

        // FIXME: rank should be size_t [].
        ASSUME(lo <= (size_t)INT_MAX);

        // Update ranks including duplicates.
        do {
            rank[row_index_from_ptr(points, p[k], 3)] = (int) lo;
            k++;
        } while (k < size && all_equal_double(pk, p[k], 3));

        // No future query needs a frontier update for the final group.
        if (k == size)
            break;

        assert(used < size);
        avl2d_node_t *node = &pool[used++];
        node->left = NULL;
        node->right = NULL;
        node->x = x;
        node->y = y;
        node->height = 1;

        if (lo == nfront) {
            // A new front starts directly with this single node.
            front[nfront++] = node;
        } else {
            /* Remove the contiguous run made redundant by (x,y).  These are
               frontier entries only; their output ranks do not change. */
            front[lo] = avl2d_update(front[lo], node);
        }
    }

    free(pool);
    free(p);
}

#endif // _PARETO_RANK3D_H_
