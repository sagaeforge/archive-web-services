import { useRef, useState } from "react";
import { ContextTree } from "./ContextTree";
import { ContextTreeFactory } from "./ContextTreeFactory";
import { ContextTreeNode } from "./ContextTreeNode";

export function useTree<
  Tree extends ContextTree,
  Factory extends ContextTreeFactory,
  FactoryValue extends ContextTreeFactory
>(
  value: FactoryValue,
  factory: Factory
): [Tree, React.Dispatch<React.SetStateAction<Tree>>] {
  const treeValue = factory.createTree(value);

  const [tree, setTree] = useState<Tree>(treeValue as Tree);
  return [tree, setTree];
}

function TreeNode<Tree extends ContextTree>({
  node,
  setTree,
}: {
  node: ContextTreeNode;
  idx: number;
  setTree?: React.Dispatch<React.SetStateAction<Tree>>;
}) {
  const onTarget2 = useRef<HTMLHeadingElement>(null);

  if (node.isVisual === false) return null;

  return (
    <>
      <li
        style={{
          paddingLeft: node.depth === 0 ? 0 : 15,
          height: "28px",
          display: "flex",
          alignItems: "center",
        }}
      >
        <span>
          <div
            style={{
              display: "inline-block",
              width: "16px",
              height: "22px",
              marginLeft: "5px",
            }}
            onMouseOver={(evnt) => {
              evnt.stopPropagation();
              if (onTarget2.current)
                onTarget2.current.style.backgroundColor = "red";
            }}
            onMouseOut={(evnt) => {
              evnt.stopPropagation();
              if (onTarget2.current)
                onTarget2.current.style.backgroundColor = "white";
            }}
            onMouseDown={(evnt) => {
              evnt.stopPropagation();
              setTree?.((prev) => {
                const copied = prev.clone() as Tree;
                let tgtNode = copied.searchNode(node.path);
                if (tgtNode) {
                  tgtNode.children.forEach((child) => {
                    child.isVisual = !child.isVisual;
                  });
                }
                return copied;
              });
            }}
          >
            {node.children.length > 0 ? (
              node.children.at(0)?.isVisual ? (
                <span>-</span>
              ) : (
                <span>+</span>
              )
            ) : null}
          </div>
        </span>
        <span>{node.key}</span>
      </li>
      <li
        style={{
          paddingLeft: node.depth === 0 ? 0 : 15,
        }}
      >
        {(node.children.length ?? -1) > 0 ? (
          <ul>
            {node.children.map((child, idx) => {
              return (
                <TreeNode key={idx} node={child} idx={idx} setTree={setTree} />
              );
            })}
          </ul>
        ) : null}
      </li>
    </>
  );
}

export function TreeView<Tree extends ContextTree>({
  tree,
  setTree,
}: {
  tree: Tree;
  setTree?: React.Dispatch<React.SetStateAction<Tree>>;
}) {
  return (
    <>
      <ul>
        {tree.root !== undefined ? (
          <TreeNode node={tree.root} idx={0} setTree={setTree} />
        ) : null}
      </ul>
    </>
  );
}
