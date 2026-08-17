import { ContextTree } from "./ContextTree";
import { ContextTreeFactoryCreateData } from "./ContextTreeFactoryCreateData";

export abstract class ContextTreeFactory {
  public abstract createTree(value: ContextTreeFactoryCreateData): ContextTree;
};