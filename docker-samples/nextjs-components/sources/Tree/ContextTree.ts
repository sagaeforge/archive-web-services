import { ContextTreeNode } from "./ContextTreeNode";

export abstract class ContextTree {
  protected _root: ContextTreeNode | undefined;

  public get root(): ContextTreeNode | undefined {
    return this._root;
  }

  public set root(root: ContextTreeNode | undefined) {
    this._root = root;
  }

  public searchNode(path: string[]): ContextTreeNode | undefined {
    if (!this._root || path.length === 0) {
      return undefined;
    }

    if (path[0] !== this._root.key) {
      return undefined;
    }

    let node: ContextTreeNode | undefined = this._root;
    for (const key of path) {
      if (!node) {
        return undefined;
      }

      if (key === node.key) {
        continue;
      }

      node = node.children.find((child) => child.key === key);
    }
    return node;
  }

  public searchNodeByPath(path: string): ContextTreeNode | undefined {
    return this.searchNode(path.split("/"));
  }

  public abstract clone(): ContextTree;
}
