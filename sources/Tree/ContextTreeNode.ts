export class ContextTreeNode {
  private _parent: ContextTreeNode | null = null;
  private _children: ContextTreeNode[] = [];
  private _value: any = null;
  private _key: string = "";
  private _isVisual = false;

  constructor(key?: string, value?: any) {
    this._key = key ?? "";
    this._value = value;
  }

  get parent(): ContextTreeNode | null {
    return this._parent;
  }

  get children(): ContextTreeNode[] {
    return this._children;
  }

  get value(): any {
    return this._value;
  }

  get key(): string {
    return this._key;
  }

  get depth(): number {
    let depth = 0;
    let node: ContextTreeNode | null = this;
    while (node) {
      depth++;
      node = node.parent;
    }
    return depth - 1;
  }

  get isVisual(): boolean {
    return this._isVisual;
  }

  get path(): string[] {
    const path: string[] = [];
    let node: ContextTreeNode | null = this;
    while (node) {
      path.unshift(node.key);
      node = node.parent;
    }
    return path;
  }

  set value(value: any) {
    this._value = value;
  }

  set isVisual(isVisual: boolean) {
    this._isVisual = isVisual;
  }

  public addChild(child: ContextTreeNode): void {
    child._parent = this;
    this._children.push(child);
  }

  public removeChild(child: ContextTreeNode): void {
    const index = this._children.indexOf(child);
    if (index > -1) {
      this._children.splice(index, 1);
    }
  }

  public removeChildren(): void {
    this._children = [];
  }

  public findChild(key: string): ContextTreeNode | null {
    return this._children.find((child) => child.key === key) ?? null;
  }

  public findChildByPath(path: string[]): ContextTreeNode | null {
    let node: ContextTreeNode | null = this;
    for (const key of path) {
      node = node.findChild(key);
      if (!node) {
        return null;
      }
    }
    return node;
  }
}
