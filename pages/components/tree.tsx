import { ContextTree } from "@/sources/Tree/ContextTree";
import { ContextTreeFactory } from "@/sources/Tree/ContextTreeFactory";
import { ContextTreeNode } from "@/sources/Tree/ContextTreeNode";
import { TreeView, useTree } from "@/sources/Tree/Tree";
import { useEffect } from "react";

class TestTree extends ContextTree {
  public clone(): ContextTree {
    let tree = new TestTree();
    Object.assign(tree, this);
    return tree;
  }
}

class TestTreeFactory extends ContextTreeFactory {
  createTree(value: any): ContextTree {
    let tree = new TestTree();

    // bfs 기반으로 트리를 생성한다.
    if (typeof value === "object") {
      tree.root = new ContextTreeNode("root");
      let queue: { parent: ContextTreeNode; value: any }[] = [];
      queue.push({ parent: tree.root, value: value });
      while (queue.length > 0) {
        let node = queue.shift();
        if (node) {
          let currentNode = node.parent;
          let keys = Object.keys(node.value);
          keys.forEach((key) => {
            let child = node?.value[key];

            // object / array일 때,
            if (typeof child === "object") {
              let newNode = new ContextTreeNode(key);
              currentNode.addChild(newNode);
              queue.push({ parent: newNode, value: child });
            } else {
              let newNode = new ContextTreeNode(key, child);
              currentNode.addChild(newNode);
            }
          });
        }
      }
    } else {
      tree.root = new ContextTreeNode("root", value);
    }
    tree.root.isVisual = true;
    return tree;
  }
}

export default function Home() {
  const [tree, setTree] = useTree<TestTree, TestTreeFactory, any>(
    {
      test1: "test1",
      test2: {
        key: "test2",
        value: "value",
        test4: { key: "test3", value: "value" },
      },
      test3: { key: "test3", value: "value" },
    },
    new TestTreeFactory()
  );

  useEffect(() => {
    console.log(tree);
  }, [tree]);

  return <TreeView tree={tree} setTree={setTree} />;
}
